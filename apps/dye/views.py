from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import DyeFormula
from .serializers import DyeInputSerializer, DyeOutputSerializer
from .ai_engine import optimize_dye


class DyeFormulaView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        s = DyeInputSerializer(data=request.data)
        if not s.is_valid():
            return Response(s.errors, status=400)
        data = s.validated_data

        try:
            ai = optimize_dye(**data)
        except Exception as e:
            return Response({'error': str(e)}, status=500)

        obj = DyeFormula.objects.create(
            user            = request.user,
            formula         = ai.get('formula', []),
            water_per_batch = ai.get('water', ''),
            temperature     = ai.get('temp', ''),
            duration        = ai.get('time', ''),
            chemical_saved  = ai.get('chemical_saved', ''),
            water_saved     = ai.get('water_saved', ''),
            **data
        )

        return Response({
            'message': 'Dye formula ready.',
            'result':  ai,
            'id':      obj.id,
        }, status=201)

    def get(self, request):
        qs = DyeFormula.objects.filter(user=request.user)
        return Response({
            'count':    qs.count(),
            'formulas': DyeOutputSerializer(qs, many=True).data
        }) 