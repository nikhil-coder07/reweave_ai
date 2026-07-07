from django.db import models
from django.conf import settings


class WasteListing(models.Model):
    """A factory posting waste material they want to sell."""
    user          = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    material_type = models.CharField(max_length=200)
    quantity_kg   = models.FloatField()
    price_per_kg  = models.FloatField()
    location      = models.CharField(max_length=200)
    description   = models.TextField(blank=True)
    ai_matches    = models.JSONField(null=True, blank=True)
    is_active     = models.BooleanField(default=True)
    created_at    = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'waste_listings'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.material_type} — {self.quantity_kg}kg — {self.user.factory_name}"


class BuyerDemand(models.Model):
    """A factory posting what raw material they want to buy."""
    user              = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True)
    buyer_name        = models.CharField(max_length=200)  # supports seeded demo entries without a real user
    material_needed   = models.CharField(max_length=200)
    min_quantity_kg    = models.FloatField(default=0)
    max_quantity_kg    = models.FloatField(null=True, blank=True)
    max_price_per_kg   = models.FloatField(default=0)
    location          = models.CharField(max_length=200)
    notes             = models.TextField(blank=True)
    is_active         = models.BooleanField(default=True)
    is_seed_data      = models.BooleanField(default=False)  # marks demo entries vs real factory posts
    created_at        = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'buyer_demands'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.buyer_name} wants {self.material_needed} — {self.location}"