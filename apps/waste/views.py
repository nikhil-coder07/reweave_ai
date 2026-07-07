from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import WasteAnalysis
from .serializers import WasteInputSerializer, WasteOutputSerializer
from .ai_engine import analyze_waste


class WasteAnalysisView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        s = WasteInputSerializer(data=request.data)
        if not s.is_valid():
            return Response(s.errors, status=400)

        data = s.validated_data

        try:
            result = analyze_waste(**data)
        except Exception as e:
            return Response({'error': f'ML prediction failed: {str(e)}'}, status=500)

        obj = WasteAnalysis.objects.create(
            user=request.user,
            product_1=result['recommended_product_1'],
            product_2=result['recommended_product_2'],
            product_3=result['recommended_product_3'],
            product_4=result['recommended_product_4'],
            product_5=result['recommended_product_5'],
            blend_ratio=result['optimal_blend_ratio'],
            manufacturability_score=result['manufacturability_score'],
            water_saved=result['water_saved'],
            co2_saved=result['co2_saved'],
            **data
        )

        return Response({
            'message': 'ML analysis complete.',
            'result':  result,
            'id':      obj.id,
        }, status=201)

    def get(self, request):
        qs = WasteAnalysis.objects.filter(user=request.user)
        return Response({
            'count': qs.count(),
            'analyses': WasteOutputSerializer(qs, many=True).data
        })