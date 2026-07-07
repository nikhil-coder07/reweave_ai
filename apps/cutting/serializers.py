from rest_framework import serializers
from .models import CuttingResult


class CuttingInputSerializer(serializers.ModelSerializer):
    class Meta:
        model  = CuttingResult
        fields = ['length_cm', 'width_cm', 'pattern_type', 'goal']


class CuttingOutputSerializer(serializers.ModelSerializer):
    class Meta:
        model  = CuttingResult
        fields = '__all__'