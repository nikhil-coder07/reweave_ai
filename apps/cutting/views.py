from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import CuttingResult
from .serializers import CuttingInputSerializer, CuttingOutputSerializer
from .ai_engine import optimize_cutting


class CuttingOptimizeView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        s = CuttingInputSerializer(data=request.data)
        if not s.is_valid():
            return Response(s.errors, status=400)
        data = s.validated_data

        try:
            result = optimize_cutting(
                length_cm    = data['length_cm'],
                width_cm     = data['width_cm'],
                pattern_type = data['pattern_type'],
                goal         = data['goal'],
            )
        except Exception as e:
            return Response({'error': f'Cutting optimization failed: {str(e)}'}, status=500)

        obj = CuttingResult.objects.create(
            user         = request.user,
            ai_layout    = result['pieces'],
            ai_yield     = result['yield'],
            ai_waste_pct = result['waste_pct'],
            ai_pieces    = result['total_pieces'],
            **data
        )

        return Response({
            'message': 'Cutting layout ready.',
            'result':  result,
            'id':      obj.id,
        }, status=201)

    def get(self, request):
        qs = CuttingResult.objects.filter(user=request.user)
        return Response({
            'count':   qs.count(),
            'results': CuttingOutputSerializer(qs, many=True).data
        })