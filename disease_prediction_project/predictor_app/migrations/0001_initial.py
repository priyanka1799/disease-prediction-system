from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name='PredictionHistory',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('patient_name', models.CharField(max_length=150)),
                ('disease_type', models.CharField(
                    choices=[('diabetes', 'Diabetes'), ('heart', 'Heart Disease'), ('kidney', 'Kidney Disease')],
                    max_length=20,
                )),
                ('predicted_stage', models.CharField(max_length=20)),
                ('severity', models.CharField(
                    choices=[
                        ('None', 'None'), ('Low', 'Low'), ('Moderate', 'Moderate'),
                        ('High', 'High'), ('Critical', 'Critical'),
                    ],
                    max_length=20,
                )),
                ('result_label', models.CharField(max_length=50)),
                ('confidence', models.FloatField(default=0.0)),
                ('input_data', models.TextField()),
                ('chart_image', models.ImageField(blank=True, null=True, upload_to='predictions/')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
            ],
            options={
                'verbose_name': 'Prediction History',
                'verbose_name_plural': 'Prediction Histories',
                'ordering': ['-created_at'],
            },
        ),
    ]
