from django import forms


class PatientNameMixin(forms.Form):
    patient_name = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter patient full name',
        }),
        label='Patient Name',
    )


# ─── Diabetes ────────────────────────────────────────────────────────────────

class DiabetesForm(PatientNameMixin):
    Pregnancies = forms.IntegerField(
        min_value=0, max_value=20,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '0–17'}),
        label='Number of Pregnancies',
    )
    Glucose = forms.FloatField(
        min_value=0, max_value=300,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '70–200 mg/dL', 'step': '0.1'}),
        label='Plasma Glucose Concentration',
    )
    BloodPressure = forms.FloatField(
        min_value=0, max_value=200,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '60–120 mm Hg', 'step': '0.1'}),
        label='Diastolic Blood Pressure (mm Hg)',
    )
    SkinThickness = forms.FloatField(
        min_value=0, max_value=100,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '0–99 mm', 'step': '0.1'}),
        label='Triceps Skinfold Thickness (mm)',
    )
    Insulin = forms.FloatField(
        min_value=0, max_value=900,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '0–846 µU/mL', 'step': '0.1'}),
        label='2-Hour Serum Insulin (µU/mL)',
    )
    BMI = forms.FloatField(
        min_value=0, max_value=70,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '18.5–40.0', 'step': '0.1'}),
        label='Body Mass Index (kg/m²)',
    )
    DiabetesPedigreeFunction = forms.FloatField(
        min_value=0, max_value=3,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '0.08–2.42', 'step': '0.001'}),
        label='Diabetes Pedigree Function',
    )
    Age = forms.IntegerField(
        min_value=1, max_value=120,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '21–81 years'}),
        label='Age (years)',
    )


# ─── Heart ───────────────────────────────────────────────────────────────────

CHEST_PAIN_CHOICES = [
    ('ATA', 'ATA — Atypical Angina'),
    ('NAP', 'NAP — Non-Anginal Pain'),
    ('ASY', 'ASY — Asymptomatic'),
    ('TA',  'TA  — Typical Angina'),
]

ECG_CHOICES = [
    ('Normal', 'Normal'),
    ('LVH', 'LVH — Left Ventricular Hypertrophy'),
    ('ST', 'ST — ST-T Wave Abnormality'),
]

SLOPE_CHOICES = [
    ('Up', 'Up — Upsloping'),
    ('Flat', 'Flat — Flat'),
    ('Down', 'Down — Downsloping'),
]


class HeartForm(PatientNameMixin):
    Age = forms.IntegerField(
        min_value=1, max_value=120,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Years'}),
        label='Age (years)',
    )
    Sex = forms.ChoiceField(
        choices=[('1', 'Male'), ('0', 'Female')],
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Sex',
    )
    ChestPainType = forms.ChoiceField(
        choices=CHEST_PAIN_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Chest Pain Type',
    )
    RestingBP = forms.FloatField(
        min_value=0, max_value=300,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'mm Hg', 'step': '0.1'}),
        label='Resting Blood Pressure (mm Hg)',
    )
    Cholesterol = forms.FloatField(
        min_value=0, max_value=600,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'mg/dL', 'step': '0.1'}),
        label='Serum Cholesterol (mg/dL)',
    )
    FastingBS = forms.ChoiceField(
        choices=[('1', 'Yes (> 120 mg/dL)'), ('0', 'No (≤ 120 mg/dL)')],
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Fasting Blood Sugar > 120 mg/dL',
    )
    RestingECG = forms.ChoiceField(
        choices=ECG_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Resting ECG Results',
    )
    MaxHR = forms.FloatField(
        min_value=50, max_value=250,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'bpm', 'step': '0.1'}),
        label='Maximum Heart Rate Achieved (bpm)',
    )
    ExerciseAngina = forms.ChoiceField(
        choices=[('1', 'Yes'), ('0', 'No')],
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Exercise-Induced Angina',
    )
    Oldpeak = forms.FloatField(
        min_value=0, max_value=10,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '0.0–6.2', 'step': '0.1'}),
        label='ST Depression (Oldpeak)',
    )
    ST_Slope = forms.ChoiceField(
        choices=SLOPE_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Slope of Peak Exercise ST Segment',
    )


# ─── Kidney ──────────────────────────────────────────────────────────────────

class KidneyForm(PatientNameMixin):
    Age = forms.IntegerField(
        min_value=1, max_value=120,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Years'}),
        label='Age (years)',
    )
    BloodPressure = forms.FloatField(
        min_value=0, max_value=200,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'mm Hg', 'step': '0.1'}),
        label='Blood Pressure (mm Hg)',
    )
    SpecificGravity = forms.FloatField(
        min_value=1.000, max_value=1.030,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '1.005–1.025', 'step': '0.001'}),
        label='Specific Gravity of Urine',
    )
    Albumin = forms.FloatField(
        min_value=0, max_value=5,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '0–5', 'step': '0.1'}),
        label='Albumin Level (0–5)',
    )
    Sugar = forms.FloatField(
        min_value=0, max_value=5,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '0–5', 'step': '0.1'}),
        label='Sugar Level (0–5)',
    )
    BloodGlucoseRandom = forms.FloatField(
        min_value=0, max_value=500,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'mg/dL', 'step': '0.1'}),
        label='Random Blood Glucose (mg/dL)',
    )
    BloodUrea = forms.FloatField(
        min_value=0, max_value=300,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'mg/dL', 'step': '0.1'}),
        label='Blood Urea (mg/dL)',
    )
    SerumCreatinine = forms.FloatField(
        min_value=0, max_value=20,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'mg/dL', 'step': '0.1'}),
        label='Serum Creatinine (mg/dL)',
    )
    Sodium = forms.FloatField(
        min_value=100, max_value=160,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'mEq/L', 'step': '0.1'}),
        label='Sodium (mEq/L)',
    )
    Potassium = forms.FloatField(
        min_value=2, max_value=10,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'mEq/L', 'step': '0.1'}),
        label='Potassium (mEq/L)',
    )
    Hemoglobin = forms.FloatField(
        min_value=3, max_value=20,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'g/dL', 'step': '0.1'}),
        label='Hemoglobin (g/dL)',
    )
    PackedCellVolume = forms.FloatField(
        min_value=10, max_value=60,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '%', 'step': '0.1'}),
        label='Packed Cell Volume (%)',
    )
    WhiteBloodCellCount = forms.FloatField(
        min_value=2000, max_value=20000,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'cells/µL', 'step': '1'}),
        label='White Blood Cell Count (cells/µL)',
    )
    RedBloodCellCount = forms.FloatField(
        min_value=1, max_value=8,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'millions/µL', 'step': '0.1'}),
        label='Red Blood Cell Count (millions/µL)',
    )
    HypertensionYes = forms.ChoiceField(
        choices=[('1', 'Yes'), ('0', 'No')],
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Hypertension',
    )
    DiabetesMellitusYes = forms.ChoiceField(
        choices=[('1', 'Yes'), ('0', 'No')],
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Diabetes Mellitus',
    )
