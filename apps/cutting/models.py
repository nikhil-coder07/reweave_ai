from django.db import models
from django.conf import settings


class CuttingResult(models.Model):
    user          = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    length_cm     = models.FloatField()
    width_cm      = models.FloatField()
    pattern_type  = models.CharField(max_length=100)
    goal          = models.CharField(max_length=100)
    ai_layout     = models.JSONField(null=True, blank=True)
    ai_yield      = models.CharField(max_length=50, blank=True)
    ai_waste_pct  = models.CharField(max_length=50, blank=True)
    ai_pieces     = models.IntegerField(null=True, blank=True)
    created_at    = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'cutting_results'
        ordering = ['-created_at']