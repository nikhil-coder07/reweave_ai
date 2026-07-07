from django.db import models
from django.conf import settings


class WasteAnalysis(models.Model):
    FABRIC_CHOICES = [
        ('cotton', 'Cotton'), ('polyester', 'Polyester'), ('denim', 'Denim'),
        ('silk', 'Silk'), ('linen', 'Linen'), ('wool', 'Wool'),
        ('nylon', 'Nylon'), ('rayon', 'Rayon'), ('jute', 'Jute'), ('canvas', 'Canvas'),
    ]
    CONDITION_CHOICES = [
        ('excellent', 'Excellent'), ('good', 'Good'),
        ('fair', 'Fair'), ('poor', 'Poor'),
    ]

    user             = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)

    # Inputs
    fabric_type      = models.CharField(max_length=50, choices=FABRIC_CHOICES)
    fiber_ratio       = models.CharField(max_length=200, blank=True)
    gsm               = models.FloatField(default=150)
    weave_type        = models.CharField(max_length=50, default='plain')
    fabric_thickness  = models.FloatField(default=1.0)
    stretchability    = models.CharField(max_length=20, default='medium')
    waste_source      = models.CharField(max_length=50, default='cutting')
    waste_form        = models.CharField(max_length=50, default='offcuts')
    quantity_kg       = models.FloatField()
    avg_piece_length_cm = models.FloatField(default=50)
    avg_piece_width_cm  = models.FloatField(default=50)
    usable_area_percentage = models.FloatField(default=70)
    condition         = models.CharField(max_length=20, choices=CONDITION_CHOICES)
    tear_level        = models.IntegerField(default=1)
    stain_level       = models.IntegerField(default=1)
    contamination_level = models.IntegerField(default=0)
    shrinkage_percentage = models.FloatField(default=3)
    current_color     = models.CharField(max_length=100, blank=True)
    color_family       = models.CharField(max_length=50, default='blue')
    dye_type           = models.CharField(max_length=50, default='reactive')
    color_fastness      = models.IntegerField(default=3)
    industry_type        = models.CharField(max_length=50, default='garment')
    production_stage      = models.CharField(max_length=50, default='cutting')

    # ML Outputs
    product_1         = models.CharField(max_length=100, blank=True)
    product_2         = models.CharField(max_length=100, blank=True)
    product_3         = models.CharField(max_length=100, blank=True)
    product_4         = models.CharField(max_length=100, blank=True)
    product_5         = models.CharField(max_length=100, blank=True)
    blend_ratio       = models.CharField(max_length=200, blank=True)
    manufacturability_score = models.IntegerField(default=0)
    water_saved       = models.CharField(max_length=100, blank=True)
    co2_saved         = models.CharField(max_length=100, blank=True)

    created_at        = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'waste_analyses'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.fabric_type} — {self.quantity_kg}kg — {self.user.factory_name}"