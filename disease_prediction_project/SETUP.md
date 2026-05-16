# 🧬 MediPredict AI — Disease Prediction System
## Complete Setup & Usage Guide

---

## 📁 Project Structure

```
disease_prediction_project/
│
├── disease_predictor/              # Django project config
│   ├── __init__.py
│   ├── settings.py                 # All settings including DATA_DIR paths
│   ├── urls.py                     # Root URL config
│   └── wsgi.py
│
├── predictor_app/                  # Main Django app
│   ├── templates/
│   │   └── predictor_app/
│   │       ├── base.html           # Base layout (Bootstrap 5, dark theme)
│   │       ├── home.html           # Dashboard with stats
│   │       ├── predict_form.html   # Generic CBV form template
│   │       ├── result.html         # Result with charts & stage display
│   │       └── history.html        # History with filters & pagination
│   │
│   ├── __init__.py
│   ├── admin.py                    # Django admin registration
│   ├── apps.py
│   ├── forms.py                    # DiabetesForm, HeartForm, KidneyForm
│   ├── ml_engine.py                # All ML logic + chart generation
│   ├── models.py                   # PredictionHistory model
│   ├── urls.py                     # App URL patterns
│   └── views.py                    # All CBVs (FormView, DetailView, ListView)
│
├── data/                           # ← PUT YOUR REAL DATA HERE
│   ├── diabetes/
│   │   ├── diabetes_data.csv       # 50 sample rows (replace with real data)
│   │   └── README.txt              # Column schema guide
│   ├── heart/
│   │   ├── heart_data.csv          # 50 sample rows (replace with real data)
│   │   └── README.txt
│   └── kidney/
│       ├── kidney_data.csv         # 50 sample rows (replace with real data)
│       └── README.txt
│
├── media/                          # Auto-created for uploads
├── manage.py
├── requirements.txt
└── SETUP.md                        # This file
```

---

## ⚡ Quick Start

### 1. Install dependencies
```bash
pip install django pandas scikit-learn numpy matplotlib seaborn Pillow
```
Or via requirements.txt:
```bash
pip install -r requirements.txt
```

### 2. Run migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 3. Create superuser (optional, for /admin)
```bash
python manage.py createsuperuser
```

### 4. Run development server
```bash
python manage.py runserver
```

### 5. Open in browser
```
http://127.0.0.1:8000/
```

---

## 🔄 Using Your Own Data

To replace sample data with real patient datasets:

1. **Keep the column structure** — refer to `data/<disease>/README.txt`
2. **Replace the CSV file** — same filename, same folder
3. **Restart the server** — models retrain automatically when CSV changes
4. No code changes needed!

### Data paths in settings.py
```python
DATA_DIR = BASE_DIR / 'data'
DIABETES_DATA_PATH = DATA_DIR / 'diabetes' / 'diabetes_data.csv'
HEART_DATA_PATH    = DATA_DIR / 'heart'    / 'heart_data.csv'
KIDNEY_DATA_PATH   = DATA_DIR / 'kidney'   / 'kidney_data.csv'
```

---

## 🌐 URLs

| URL                         | View                     | Description           |
|-----------------------------|--------------------------|-----------------------|
| `/`                         | HomeView                 | Dashboard + stats     |
| `/predict/diabetes/`        | DiabetesPredictView      | Diabetes form         |
| `/predict/heart/`           | HeartPredictView         | Heart disease form    |
| `/predict/kidney/`          | KidneyPredictView        | Kidney disease form   |
| `/result/<pk>/`             | PredictionResultView     | Result + charts       |
| `/history/`                 | PredictionHistoryView    | Patient history list  |
| `/history/delete/<pk>/`     | DeletePredictionView     | Delete a record       |
| `/admin/`                   | Django Admin             | DB management         |

---

## 🧠 ML Architecture

- **Algorithm**: Random Forest Classifier (100 trees)
- **Pipeline**: StandardScaler → RandomForestClassifier
- **Stage Logic**: Rule-based clinical thresholds on top of ML output
- **Stages**: Stage 0 (None) → Stage 4 (Critical)
- **Charts**: Matplotlib (dark theme) — indicators vs normal, stage bar, dataset distribution

---

## 🏥 Disease Coverage

| Disease  | Features | Stage Range | Key Biomarkers            |
|----------|----------|-------------|---------------------------|
| Diabetes | 8        | 0–4         | Glucose, BMI, Insulin     |
| Heart    | 11       | 0–4         | Cholesterol, ECG, Oldpeak |
| Kidney   | 16       | 0–4         | Creatinine, Albumin, Hgb  |
