from django.urls import path
from .views import (
    HomeView,
    DiabetesPredictView,
    HeartPredictView,
    KidneyPredictView,
    PredictionResultView,
    PredictionHistoryView,
    DeletePredictionView,
)

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('predict/diabetes/', DiabetesPredictView.as_view(), name='predict_diabetes'),
    path('predict/heart/', HeartPredictView.as_view(), name='predict_heart'),
    path('predict/kidney/', KidneyPredictView.as_view(), name='predict_kidney'),
    path('result/<int:pk>/', PredictionResultView.as_view(), name='prediction_result'),
    path('history/', PredictionHistoryView.as_view(), name='history'),
    path('history/delete/<int:pk>/', DeletePredictionView.as_view(), name='delete_prediction'),
]
