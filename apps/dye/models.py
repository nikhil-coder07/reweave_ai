from django.db import models
from django.conf import settings


class DyeFormula(models.Model):
    user             = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    current_color    = models.CharField(max_length=100)
    target_color     = models.CharField(max_length=100)
    fiber_type       = models.CharField(max_length=100)
    batch_weight_kg  = models.FloatField()

    # AI Results
    formula          = models.JSONField(null=True, blank=True)
    water_per_batch  = models.CharField(max_length=100, blank=True)
    temperature      = models.CharField(max_length=50, blank=True)
    duration         = models.CharField(max_length=50, blank=True)
    chemical_saved   = models.CharField(max_length=100, blank=True)
    water_saved      = models.CharField(max_length=100, blank=True)

    created_at       = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'dye_formulas'
        ordering = ['-created_at']