"""
views.py — Disease Predictor CBVs
==================================
All views follow Django MVT with Class-Based Views.
"""

import json

from django.conf import settings
from django.views.generic import TemplateView, FormView, ListView, DetailView
from django.urls import reverse_lazy
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages

from .forms import DiabetesForm, HeartForm, KidneyForm
from .models import PredictionHistory
from . import ml_engine


# ─────────────────────────────────────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def _split_form_data(cleaned_data: dict):
    """Return (patient_name, form_data_dict) without mutating cleaned_data."""
    patient_name = cleaned_data.get('patient_name', 'Unknown')
    form_data = {k: str(v) for k, v in cleaned_data.items() if k != 'patient_name'}
    return patient_name, form_data


def _prepare_session_result(result: dict, record_id: int) -> dict:
    """Store only JSON-serialisable data in the session."""
    return {
        'record_id': record_id,
        'chart_b64': result.get('chart_b64', ''),
        'stage': result.get('stage', ''),
        'severity': result.get('severity', ''),
        'confidence': result.get('confidence', 0),
    }


# ─────────────────────────────────────────────────────────────────────────────
#  HOME
# ─────────────────────────────────────────────────────────────────────────────

class HomeView(TemplateView):
    template_name = 'predictor_app/home.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['total_predictions'] = PredictionHistory.objects.count()
        ctx['diabetes_count'] = PredictionHistory.objects.filter(disease_type='diabetes').count()
        ctx['heart_count'] = PredictionHistory.objects.filter(disease_type='heart').count()
        ctx['kidney_count'] = PredictionHistory.objects.filter(disease_type='kidney').count()
        ctx['recent_predictions'] = PredictionHistory.objects.all()[:5]
        return ctx


# ─────────────────────────────────────────────────────────────────────────────
#  DIABETES
# ─────────────────────────────────────────────────────────────────────────────

class DiabetesPredictView(FormView):
    template_name = 'predictor_app/predict_form.html'
    form_class = DiabetesForm
    success_url = reverse_lazy('home')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['disease_name'] = 'Diabetes'
        ctx['disease_type'] = 'diabetes'
        ctx['disease_icon'] = '🩸'
        ctx['disease_color'] = '#f59e0b'
        return ctx

    def form_valid(self, form):
        patient_name, form_data = _split_form_data(form.cleaned_data)
        result = ml_engine.predict_diabetes(form_data, str(settings.DIABETES_DATA_PATH))
        record = PredictionHistory.objects.create(
            patient_name=patient_name,
            disease_type='diabetes',
            predicted_stage=result['stage'],
            severity=result['severity'],
            result_label=result['result_label'],
            confidence=result['confidence'],
            input_data=json.dumps(form_data),
        )
        self.request.session['last_result'] = _prepare_session_result(result, record.id)
        return redirect('prediction_result', pk=record.id)


# ─────────────────────────────────────────────────────────────────────────────
#  HEART
# ─────────────────────────────────────────────────────────────────────────────

class HeartPredictView(FormView):
    template_name = 'predictor_app/predict_form.html'
    form_class = HeartForm
    success_url = reverse_lazy('home')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['disease_name'] = 'Heart Disease'
        ctx['disease_type'] = 'heart'
        ctx['disease_icon'] = '❤️'
        ctx['disease_color'] = '#ef4444'
        return ctx

    def form_valid(self, form):
        patient_name, form_data = _split_form_data(form.cleaned_data)
        result = ml_engine.predict_heart(form_data, str(settings.HEART_DATA_PATH))
        record = PredictionHistory.objects.create(
            patient_name=patient_name,
            disease_type='heart',
            predicted_stage=result['stage'],
            severity=result['severity'],
            result_label=result['result_label'],
            confidence=result['confidence'],
            input_data=json.dumps(form_data),
        )
        self.request.session['last_result'] = _prepare_session_result(result, record.id)
        return redirect('prediction_result', pk=record.id)


# ─────────────────────────────────────────────────────────────────────────────
#  KIDNEY
# ─────────────────────────────────────────────────────────────────────────────

class KidneyPredictView(FormView):
    template_name = 'predictor_app/predict_form.html'
    form_class = KidneyForm
    success_url = reverse_lazy('home')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['disease_name'] = 'Kidney Disease'
        ctx['disease_type'] = 'kidney'
        ctx['disease_icon'] = '🫘'
        ctx['disease_color'] = '#6366f1'
        return ctx

    def form_valid(self, form):
        patient_name, form_data = _split_form_data(form.cleaned_data)
        result = ml_engine.predict_kidney(form_data, str(settings.KIDNEY_DATA_PATH))
        record = PredictionHistory.objects.create(
            patient_name=patient_name,
            disease_type='kidney',
            predicted_stage=result['stage'],
            severity=result['severity'],
            result_label=result['result_label'],
            confidence=result['confidence'],
            input_data=json.dumps(form_data),
        )
        self.request.session['last_result'] = _prepare_session_result(result, record.id)
        return redirect('prediction_result', pk=record.id)


# ─────────────────────────────────────────────────────────────────────────────
#  RESULT
# ─────────────────────────────────────────────────────────────────────────────

class PredictionResultView(DetailView):
    model = PredictionHistory
    template_name = 'predictor_app/result.html'
    context_object_name = 'record'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        record = self.object
        session_data = self.request.session.get('last_result', {})

        # Use session chart if available; otherwise regenerate
        chart_b64 = session_data.get('chart_b64', '')
        if not chart_b64:
            form_data = record.get_input_data_dict()
            try:
                if record.disease_type == 'diabetes':
                    res = ml_engine.predict_diabetes(form_data, str(settings.DIABETES_DATA_PATH))
                elif record.disease_type == 'heart':
                    res = ml_engine.predict_heart(form_data, str(settings.HEART_DATA_PATH))
                else:
                    res = ml_engine.predict_kidney(form_data, str(settings.KIDNEY_DATA_PATH))
                chart_b64 = res.get('chart_b64', '')
            except Exception:
                chart_b64 = ''

        ctx['chart_b64'] = chart_b64
        ctx['stage_info'] = ml_engine.STAGE_INFO
        ctx['severity_colors'] = ml_engine.SEVERITY_COLORS
        ctx['input_data'] = record.get_input_data_dict()
        ctx['all_stages'] = list(ml_engine.STAGE_INFO.keys())
        return ctx


# ─────────────────────────────────────────────────────────────────────────────
#  HISTORY
# ─────────────────────────────────────────────────────────────────────────────

class PredictionHistoryView(ListView):
    model = PredictionHistory
    template_name = 'predictor_app/history.html'
    context_object_name = 'predictions'
    paginate_by = 15

    def get_queryset(self):
        qs = PredictionHistory.objects.all()
        disease  = self.request.GET.get('disease', '').strip()
        severity = self.request.GET.get('severity', '').strip()
        search   = self.request.GET.get('search', '').strip()
        if disease:
            qs = qs.filter(disease_type=disease)
        if severity:
            qs = qs.filter(severity=severity)
        if search:
            qs = qs.filter(patient_name__icontains=search)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['severity_colors'] = ml_engine.SEVERITY_COLORS
        ctx['filter_disease']  = self.request.GET.get('disease', '')
        ctx['filter_severity'] = self.request.GET.get('severity', '')
        ctx['search_query']    = self.request.GET.get('search', '')
        ctx['stats'] = {
            'total':    PredictionHistory.objects.count(),
            'diabetes': PredictionHistory.objects.filter(disease_type='diabetes').count(),
            'heart':    PredictionHistory.objects.filter(disease_type='heart').count(),
            'kidney':   PredictionHistory.objects.filter(disease_type='kidney').count(),
        }
        return ctx


# ─────────────────────────────────────────────────────────────────────────────
#  DELETE
# ─────────────────────────────────────────────────────────────────────────────

class DeletePredictionView(TemplateView):
    """Delete a single history record (GET request with confirm dialog in template)."""
    def get(self, request, pk, *args, **kwargs):
        record = get_object_or_404(PredictionHistory, pk=pk)
        record.delete()
        messages.success(request, 'Record deleted successfully.')
        return redirect('history')
