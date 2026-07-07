from rest_framework import serializers
from .models import DyeFormula


class DyeInputSerializer(serializers.ModelSerializer):
    class Meta:
        model  = DyeFormula
        fields = ['current_color', 'target_color', 'fiber_type', 'batch_weight_kg']


class DyeOutputSerializer(serializers.ModelSerializer):
    class Meta:
        model  = DyeFormula
        fields = '__all__'
        