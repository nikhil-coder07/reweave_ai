from rest_framework import serializers
from .models import WasteListing, BuyerDemand


class ListingInputSerializer(serializers.ModelSerializer):
    class Meta:
        model  = WasteListing
        fields = ['material_type', 'quantity_kg', 'price_per_kg', 'location', 'description']


class ListingOutputSerializer(serializers.ModelSerializer):
    class Meta:
        model  = WasteListing
        fields = '__all__'


class DemandInputSerializer(serializers.ModelSerializer):
    class Meta:
        model  = BuyerDemand
        fields = ['buyer_name', 'material_needed', 'min_quantity_kg',
                  'max_quantity_kg', 'max_price_per_kg', 'location', 'notes']


class DemandOutputSerializer(serializers.ModelSerializer):
    class Meta:
        model  = BuyerDemand
        fields = '__all__'