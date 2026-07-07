from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from ml.waste_forecaster import forecast


class WasteForecastView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        d = request.data
        required = ['product_type', 'fabric_type', 'order_quantity', 'cloth_width_cm']
        missing  = [f for f in required if not d.get(f)]
        if missing:
            return Response({'error': f'Missing fields: {", ".join(missing)}'}, status=400)
        try:
            result = forecast(
                product_type   = d['product_type'],
                fabric_type    = d['fabric_type'],
                order_quantity = int(d['order_quantity']),
                cloth_width_cm = int(d['cloth_width_cm']),
                start_date     = d.get('start_date'),
            )
            return Response({'message': 'Forecast complete.', 'result': result}, status=200)
        except Exception as e:
            return Response({'error': str(e)}, status=500)
        