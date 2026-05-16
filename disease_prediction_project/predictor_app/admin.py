from django.contrib import admin
from .models import PredictionHistory


@admin.register(PredictionHistory)
class PredictionHistoryAdmin(admin.ModelAdmin):
    list_display = ('patient_name', 'disease_type', 'predicted_stage', 'severity', 'confidence', 'created_at')
    list_filter = ('disease_type', 'severity', 'predicted_stage')
    search_fields = ('patient_name',)
    readonly_fields = ('created_at', 'input_data', 'chart_image')
    ordering = ('-created_at',)
