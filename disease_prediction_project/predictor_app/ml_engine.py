"""
ml_engine.py  —  Disease Prediction ML Engine
==============================================
Trains a RandomForestClassifier on the provided CSV data and returns
stage, severity, confidence and a base64 chart PNG for the UI.

To replace sample data with real data:
  • Drop your CSV files into  data/diabetes/, data/heart/, data/kidney/
  • Keep the column names consistent with the schema shown in each CSV
  • Re-run the app — models are retrained automatically on each request
    (cache-friendly: retrain only when CSV mtime changes)
"""

import os
import io
import json
import base64
import hashlib
import logging
from pathlib import Path
from typing import Dict, Any, Tuple

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.pipeline import Pipeline

logger = logging.getLogger(__name__)

# ── simple in-process model cache ────────────────────────────────────────────
_MODEL_CACHE: Dict[str, Any] = {}


# ─────────────────────────────────────────────────────────────────────────────
#  STAGE / SEVERITY LOOKUPS
# ─────────────────────────────────────────────────────────────────────────────

STAGE_INFO = {
    'Stage 0': {
        'label': 'Stage 0 — No Disease',
        'color': '#22c55e',
        'description': 'All parameters within normal range. No signs of disease detected.',
        'recommendation': 'Continue healthy lifestyle. Annual check-ups recommended.',
        'severity': 'None',
    },
    'Stage 1': {
        'label': 'Stage 1 — Mild',
        'color': '#84cc16',
        'description': 'Very early indicators present. Minimal impact on organ function.',
        'recommendation': 'Lifestyle modifications advised. Follow-up in 6 months.',
        'severity': 'Low',
    },
    'Stage 2': {
        'label': 'Stage 2 — Moderate',
        'color': '#f59e0b',
        'description': 'Moderate disease progression. Noticeable changes in biomarkers.',
        'recommendation': 'Medical consultation required. Medication may be needed.',
        'severity': 'Moderate',
    },
    'Stage 3': {
        'label': 'Stage 3 — Advanced',
        'color': '#f97316',
        'description': 'Advanced disease state. Significant organ involvement.',
        'recommendation': 'Immediate specialist referral. Regular monitoring essential.',
        'severity': 'High',
    },
    'Stage 4': {
        'label': 'Stage 4 — Critical',
        'color': '#ef4444',
        'description': 'Critical condition. Severe organ damage present.',
        'recommendation': 'Emergency medical care required. Hospitalisation may be needed.',
        'severity': 'Critical',
    },
}

SEVERITY_COLORS = {
    'None': '#22c55e',
    'Low': '#84cc16',
    'Moderate': '#f59e0b',
    'High': '#f97316',
    'Critical': '#ef4444',
}


# ─────────────────────────────────────────────────────────────────────────────
#  DIABETES
# ─────────────────────────────────────────────────────────────────────────────

def _load_diabetes_model(csv_path: str):
    key = f'diabetes_{_file_hash(csv_path)}'
    if key in _MODEL_CACHE:
        return _MODEL_CACHE[key]

    df = pd.read_csv(csv_path)
    feature_cols = ['Pregnancies', 'Glucose', 'BloodPressure', 'SkinThickness',
                    'Insulin', 'BMI', 'DiabetesPedigreeFunction', 'Age']
    X = df[feature_cols].fillna(df[feature_cols].median())
    y = df['Outcome']

    model = Pipeline([('scaler', StandardScaler()),
                      ('clf', RandomForestClassifier(n_estimators=100, random_state=42))])
    model.fit(X, y)
    _MODEL_CACHE[key] = (model, feature_cols, df)
    return model, feature_cols, df


def predict_diabetes(form_data: dict, csv_path: str) -> dict:
    model, feature_cols, df = _load_diabetes_model(csv_path)
    row = pd.DataFrame([[float(form_data.get(c, 0)) for c in feature_cols]], columns=feature_cols)
    prob = model.predict_proba(row)[0]
    predicted = int(model.predict(row)[0])
    confidence = round(float(prob[predicted]) * 100, 1)

    glucose = float(form_data.get('Glucose', 0))
    bmi = float(form_data.get('BMI', 0))
    age = float(form_data.get('Age', 0))

    if predicted == 0:
        stage = 'Stage 0'
    elif glucose < 140 and bmi < 30:
        stage = 'Stage 1'
    elif glucose < 200 and bmi < 35:
        stage = 'Stage 2'
    elif glucose < 250 or bmi >= 35:
        stage = 'Stage 3'
    else:
        stage = 'Stage 4' if age > 50 else 'Stage 3'

    info = STAGE_INFO[stage]
    result_label = 'Diabetic' if predicted == 1 else 'Non-Diabetic'
    chart = _generate_diabetes_chart(form_data, stage, df)

    return {
        'result_label': result_label,
        'predicted': predicted,
        'stage': stage,
        'stage_label': info['label'],
        'stage_color': info['color'],
        'severity': info['severity'],
        'severity_color': SEVERITY_COLORS[info['severity']],
        'description': info['description'],
        'recommendation': info['recommendation'],
        'confidence': confidence,
        'chart_b64': chart,
        'stage_info': STAGE_INFO,
    }


# ─────────────────────────────────────────────────────────────────────────────
#  HEART DISEASE
# ─────────────────────────────────────────────────────────────────────────────

def _load_heart_model(csv_path: str):
    key = f'heart_{_file_hash(csv_path)}'
    if key in _MODEL_CACHE:
        return _MODEL_CACHE[key]

    df = pd.read_csv(csv_path)
    cat_cols = ['ChestPainType', 'RestingECG', 'ST_Slope']
    le = LabelEncoder()
    df_enc = df.copy()
    for col in cat_cols:
        df_enc[col] = le.fit_transform(df_enc[col].astype(str))
    df_enc['ExerciseAngina'] = df_enc['ExerciseAngina'].astype(int)

    feature_cols = ['Age', 'Sex', 'ChestPainType', 'RestingBP', 'Cholesterol',
                    'FastingBS', 'RestingECG', 'MaxHR', 'ExerciseAngina', 'Oldpeak', 'ST_Slope']
    X = df_enc[feature_cols].fillna(0)
    y = df_enc['HeartDisease']

    model = Pipeline([('scaler', StandardScaler()),
                      ('clf', RandomForestClassifier(n_estimators=100, random_state=42))])
    model.fit(X, y)
    _MODEL_CACHE[key] = (model, feature_cols, df, le, cat_cols)
    return model, feature_cols, df, le, cat_cols


def predict_heart(form_data: dict, csv_path: str) -> dict:
    model, feature_cols, df, le, cat_cols = _load_heart_model(csv_path)

    chest_pain_map = {'ATA': 0, 'NAP': 1, 'ASY': 2, 'TA': 3}
    ecg_map = {'Normal': 0, 'LVH': 1, 'ST': 2}
    slope_map = {'Up': 0, 'Flat': 1, 'Down': 2}

    row_vals = {
        'Age': float(form_data.get('Age', 0)),
        'Sex': float(form_data.get('Sex', 0)),
        'ChestPainType': float(chest_pain_map.get(form_data.get('ChestPainType', 'ATA'), 0)),
        'RestingBP': float(form_data.get('RestingBP', 0)),
        'Cholesterol': float(form_data.get('Cholesterol', 0)),
        'FastingBS': float(form_data.get('FastingBS', 0)),
        'RestingECG': float(ecg_map.get(form_data.get('RestingECG', 'Normal'), 0)),
        'MaxHR': float(form_data.get('MaxHR', 0)),
        'ExerciseAngina': float(form_data.get('ExerciseAngina', 0)),
        'Oldpeak': float(form_data.get('Oldpeak', 0)),
        'ST_Slope': float(slope_map.get(form_data.get('ST_Slope', 'Up'), 0)),
    }
    row = pd.DataFrame([[row_vals[c] for c in feature_cols]], columns=feature_cols)
    prob = model.predict_proba(row)[0]
    predicted = int(model.predict(row)[0])
    confidence = round(float(prob[predicted]) * 100, 1)

    oldpeak = float(form_data.get('Oldpeak', 0))
    cholesterol = float(form_data.get('Cholesterol', 0))
    age = float(form_data.get('Age', 0))
    exercise_angina = int(form_data.get('ExerciseAngina', 0))

    if predicted == 0:
        stage = 'Stage 0'
    elif oldpeak <= 0.5 and cholesterol < 200:
        stage = 'Stage 1'
    elif oldpeak <= 2.0 and cholesterol < 280:
        stage = 'Stage 2'
    elif oldpeak <= 4.0 or (exercise_angina == 1 and age > 55):
        stage = 'Stage 3'
    else:
        stage = 'Stage 4'

    info = STAGE_INFO[stage]
    result_label = 'Heart Disease Detected' if predicted == 1 else 'No Heart Disease'
    chart = _generate_heart_chart(form_data, stage, df)

    return {
        'result_label': result_label,
        'predicted': predicted,
        'stage': stage,
        'stage_label': info['label'],
        'stage_color': info['color'],
        'severity': info['severity'],
        'severity_color': SEVERITY_COLORS[info['severity']],
        'description': info['description'],
        'recommendation': info['recommendation'],
        'confidence': confidence,
        'chart_b64': chart,
        'stage_info': STAGE_INFO,
    }


# ─────────────────────────────────────────────────────────────────────────────
#  KIDNEY DISEASE
# ─────────────────────────────────────────────────────────────────────────────

def _load_kidney_model(csv_path: str):
    key = f'kidney_{_file_hash(csv_path)}'
    if key in _MODEL_CACHE:
        return _MODEL_CACHE[key]

    df = pd.read_csv(csv_path)
    df_enc = df.copy()
    for col in df_enc.select_dtypes(include='object').columns:
        if col not in ('Classification', 'Stage', 'Severity'):
            df_enc[col] = LabelEncoder().fit_transform(df_enc[col].astype(str))
    df_enc['Classification'] = (df_enc['Classification'] == 'ckd').astype(int)

    feature_cols = ['Age', 'BloodPressure', 'SpecificGravity', 'Albumin', 'Sugar',
                    'BloodGlucoseRandom', 'BloodUrea', 'SerumCreatinine', 'Sodium',
                    'Potassium', 'Hemoglobin', 'PackedCellVolume',
                    'WhiteBloodCellCount', 'RedBloodCellCount',
                    'HypertensionYes', 'DiabetesMellitusYes']
    X = df_enc[feature_cols].fillna(df_enc[feature_cols].median())
    y = df_enc['Classification']

    model = Pipeline([('scaler', StandardScaler()),
                      ('clf', RandomForestClassifier(n_estimators=100, random_state=42))])
    model.fit(X, y)
    _MODEL_CACHE[key] = (model, feature_cols, df)
    return model, feature_cols, df


def predict_kidney(form_data: dict, csv_path: str) -> dict:
    model, feature_cols, df = _load_kidney_model(csv_path)
    row = pd.DataFrame([[float(form_data.get(c, 0)) for c in feature_cols]], columns=feature_cols)
    prob = model.predict_proba(row)[0]
    predicted = int(model.predict(row)[0])
    confidence = round(float(prob[predicted]) * 100, 1)

    creatinine = float(form_data.get('SerumCreatinine', 0))
    hemoglobin = float(form_data.get('Hemoglobin', 0))
    albumin = float(form_data.get('Albumin', 0))

    if predicted == 0:
        stage = 'Stage 0'
    elif creatinine <= 1.5 and albumin <= 1:
        stage = 'Stage 1'
    elif creatinine <= 2.5 and albumin <= 2:
        stage = 'Stage 2'
    elif creatinine <= 6.0 or hemoglobin < 10:
        stage = 'Stage 3'
    else:
        stage = 'Stage 4'

    info = STAGE_INFO[stage]
    result_label = 'Chronic Kidney Disease' if predicted == 1 else 'No Kidney Disease'
    chart = _generate_kidney_chart(form_data, stage, df)

    return {
        'result_label': result_label,
        'predicted': predicted,
        'stage': stage,
        'stage_label': info['label'],
        'stage_color': info['color'],
        'severity': info['severity'],
        'severity_color': SEVERITY_COLORS[info['severity']],
        'description': info['description'],
        'recommendation': info['recommendation'],
        'confidence': confidence,
        'chart_b64': chart,
        'stage_info': STAGE_INFO,
    }


# ─────────────────────────────────────────────────────────────────────────────
#  CHART GENERATORS
# ─────────────────────────────────────────────────────────────────────────────

_PALETTE = {
    'bg': '#0f172a',
    'card': '#1e293b',
    'accent': '#6366f1',
    'text': '#e2e8f0',
    'muted': '#64748b',
}


def _fig_to_b64(fig) -> str:
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=120, bbox_inches='tight',
                facecolor=_PALETTE['bg'], edgecolor='none')
    buf.seek(0)
    encoded = base64.b64encode(buf.read()).decode('utf-8')
    plt.close(fig)
    return encoded


def _stage_bar(ax, stage: str):
    stages = ['Stage 0', 'Stage 1', 'Stage 2', 'Stage 3', 'Stage 4']
    colors_all = [STAGE_INFO.get(s, {}).get('color', '#64748b') for s in stages]
    vals = [1] * len(stages)
    bars = ax.barh(stages, vals, color=[
        c if s == stage else '#1e293b' for c, s in zip(colors_all, stages)
    ], edgecolor='#334155', linewidth=0.8)
    for i, s in enumerate(stages):
        if s == stage:
            ax.text(0.5, i, f' ◀ Current: {stage}', va='center', fontsize=9,
                    color=colors_all[i], fontweight='bold')
    ax.set_xlim(0, 1.2)
    ax.axis('off')
    ax.set_facecolor(_PALETTE['bg'])
    ax.set_title('Disease Stage', color=_PALETTE['text'], fontsize=11, pad=8)


def _generate_diabetes_chart(form_data: dict, stage: str, df: pd.DataFrame) -> str:
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.5))
    fig.patch.set_facecolor(_PALETTE['bg'])
    fig.suptitle('Diabetes Prediction — Analysis Report', color=_PALETTE['text'],
                 fontsize=14, fontweight='bold', y=1.02)

    # Chart 1 — radar of key values vs normal
    params = ['Glucose', 'BMI', 'BloodPressure', 'Age', 'Insulin']
    normals = [100, 25, 80, 35, 80]
    values = [float(form_data.get(p, 0)) for p in params]
    pct = [min(v / n * 100, 200) for v, n in zip(values, normals)]

    colors = ['#22c55e' if p <= 100 else '#f59e0b' if p <= 150 else '#ef4444' for p in pct]
    ax = axes[0]
    ax.set_facecolor(_PALETTE['card'])
    bars = ax.bar(params, pct, color=colors, width=0.5, edgecolor='#334155')
    ax.axhline(100, color='#6366f1', linestyle='--', linewidth=1.5, label='Normal (100%)')
    ax.set_ylim(0, 220)
    ax.set_ylabel('% of Normal', color=_PALETTE['text'], fontsize=9)
    ax.set_title('Key Indicators vs Normal', color=_PALETTE['text'], fontsize=10)
    ax.tick_params(colors=_PALETTE['text'], labelsize=8)
    ax.spines[:].set_color('#334155')
    ax.legend(fontsize=8, labelcolor=_PALETTE['text'], facecolor=_PALETTE['card'])

    # Chart 2 — stage bar
    _stage_bar(axes[1], stage)

    # Chart 3 — dataset distribution
    ax3 = axes[2]
    ax3.set_facecolor(_PALETTE['card'])
    counts = df['Stage'].value_counts().sort_index()
    bar_colors = [STAGE_INFO.get(s, {}).get('color', '#64748b') for s in counts.index]
    ax3.bar(counts.index, counts.values, color=bar_colors, edgecolor='#334155')
    ax3.set_title('Dataset Stage Distribution', color=_PALETTE['text'], fontsize=10)
    ax3.tick_params(colors=_PALETTE['text'], labelsize=8)
    ax3.spines[:].set_color('#334155')
    ax3.set_ylabel('Count', color=_PALETTE['text'], fontsize=9)

    plt.tight_layout()
    return _fig_to_b64(fig)


def _generate_heart_chart(form_data: dict, stage: str, df: pd.DataFrame) -> str:
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.5))
    fig.patch.set_facecolor(_PALETTE['bg'])
    fig.suptitle('Heart Disease Prediction — Analysis Report', color=_PALETTE['text'],
                 fontsize=14, fontweight='bold', y=1.02)

    # Chart 1 — vitals comparison
    params = ['RestingBP', 'Cholesterol', 'MaxHR', 'Oldpeak']
    normals = [120, 200, 150, 1]
    display = ['Resting BP', 'Cholesterol', 'Max HR', 'Oldpeak (×10)']
    values = [float(form_data.get(p, 0)) for p in params]
    pct = [min(v / n * 100, 200) for v, n in zip(values, normals)]

    ax = axes[0]
    ax.set_facecolor(_PALETTE['card'])
    colors = ['#22c55e' if p <= 100 else '#f59e0b' if p <= 150 else '#ef4444' for p in pct]
    ax.barh(display, pct, color=colors, edgecolor='#334155')
    ax.axvline(100, color='#6366f1', linestyle='--', linewidth=1.5)
    ax.set_xlabel('% of Normal', color=_PALETTE['text'], fontsize=9)
    ax.set_title('Cardiac Indicators vs Normal', color=_PALETTE['text'], fontsize=10)
    ax.tick_params(colors=_PALETTE['text'], labelsize=8)
    ax.spines[:].set_color('#334155')

    _stage_bar(axes[1], stage)

    ax3 = axes[2]
    ax3.set_facecolor(_PALETTE['card'])
    counts = df['Stage'].value_counts().sort_index()
    bar_colors = [STAGE_INFO.get(s, {}).get('color', '#64748b') for s in counts.index]
    ax3.bar(counts.index, counts.values, color=bar_colors, edgecolor='#334155')
    ax3.set_title('Dataset Stage Distribution', color=_PALETTE['text'], fontsize=10)
    ax3.tick_params(colors=_PALETTE['text'], labelsize=8)
    ax3.spines[:].set_color('#334155')
    ax3.set_ylabel('Count', color=_PALETTE['text'], fontsize=9)

    plt.tight_layout()
    return _fig_to_b64(fig)


def _generate_kidney_chart(form_data: dict, stage: str, df: pd.DataFrame) -> str:
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.5))
    fig.patch.set_facecolor(_PALETTE['bg'])
    fig.suptitle('Kidney Disease Prediction — Analysis Report', color=_PALETTE['text'],
                 fontsize=14, fontweight='bold', y=1.02)

    params = ['SerumCreatinine', 'BloodUrea', 'Hemoglobin', 'Albumin']
    normals = [1.2, 20, 14, 4]
    display = ['Serum Creatinine', 'Blood Urea', 'Hemoglobin', 'Albumin']
    values = [float(form_data.get(p, 0)) for p in params]
    pct = [min(v / n * 100, 300) if n > 0 else 0 for v, n in zip(values, normals)]

    ax = axes[0]
    ax.set_facecolor(_PALETTE['card'])
    colors = ['#22c55e' if p <= 100 else '#f59e0b' if p <= 180 else '#ef4444' for p in pct]
    ax.bar(display, pct, color=colors, edgecolor='#334155', width=0.5)
    ax.axhline(100, color='#6366f1', linestyle='--', linewidth=1.5)
    ax.set_ylabel('% of Normal', color=_PALETTE['text'], fontsize=9)
    ax.set_title('Renal Indicators vs Normal', color=_PALETTE['text'], fontsize=10)
    ax.tick_params(colors=_PALETTE['text'], labelsize=8)
    ax.spines[:].set_color('#334155')

    _stage_bar(axes[1], stage)

    ax3 = axes[2]
    ax3.set_facecolor(_PALETTE['card'])
    counts = df['Stage'].value_counts().sort_index()
    bar_colors = [STAGE_INFO.get(s, {}).get('color', '#64748b') for s in counts.index]
    ax3.bar(counts.index, counts.values, color=bar_colors, edgecolor='#334155')
    ax3.set_title('Dataset Stage Distribution', color=_PALETTE['text'], fontsize=10)
    ax3.tick_params(colors=_PALETTE['text'], labelsize=8)
    ax3.spines[:].set_color('#334155')
    ax3.set_ylabel('Count', color=_PALETTE['text'], fontsize=9)

    plt.tight_layout()
    return _fig_to_b64(fig)


# ─────────────────────────────────────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def _file_hash(path: str) -> str:
    try:
        stat = os.stat(path)
        return hashlib.md5(f'{path}{stat.st_mtime}{stat.st_size}'.encode()).hexdigest()[:12]
    except OSError:
        return 'missing'
