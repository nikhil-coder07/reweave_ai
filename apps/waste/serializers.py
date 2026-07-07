from rest_framework import serializers
from .models import WasteAnalysis


class WasteInputSerializer(serializers.ModelSerializer):
    class Meta:
        model  = WasteAnalysis
        fields = [
            'fabric_type','fiber_ratio','gsm','weave_type','fabric_thickness',
            'stretchability','waste_source','waste_form','quantity_kg',
            'avg_piece_length_cm','avg_piece_width_cm','usable_area_percentage',
            'condition','tear_level','stain_level','contamination_level',
            'shrinkage_percentage','current_color','color_family','dye_type',
            'color_fastness','industry_type','production_stage',
        ]


class WasteOutputSerializer(serializers.ModelSerializer):
    class Meta:
        model  = WasteAnalysis
        fields = '__all__'