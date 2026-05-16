from django.db import models
import json


DISEASE_CHOICES = [
    ('diabetes', 'Diabetes'),
    ('heart', 'Heart Disease'),
    ('kidney', 'Kidney Disease'),
]

SEVERITY_CHOICES = [
    ('None', 'None'),
    ('Low', 'Low'),
    ('Moderate', 'Moderate'),
    ('High', 'High'),
    ('Critical', 'Critical'),
]


class PredictionHistory(models.Model):
    """Stores every prediction made, linked to a patient name."""
    patient_name = models.CharField(max_length=150)
    disease_type = models.CharField(max_length=20, choices=DISEASE_CHOICES)
    predicted_stage = models.CharField(max_length=20)
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES)
    result_label = models.CharField(max_length=50)          # e.g. "Diabetic" / "No Disease"
    confidence = models.FloatField(default=0.0)             # prediction probability %
    input_data = models.TextField()                          # JSON blob of form inputs
    chart_image = models.ImageField(upload_to='predictions/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Prediction History'
        verbose_name_plural = 'Prediction Histories'

    def __str__(self):
        return f"{self.patient_name} — {self.get_disease_type_display()} [{self.predicted_stage}] on {self.created_at:%d %b %Y}"

    def get_input_data_dict(self):
        try:
            return json.loads(self.input_data)
        except (json.JSONDecodeError, TypeError):
            return {}
