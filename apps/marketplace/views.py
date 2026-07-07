from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import WasteListing, BuyerDemand
from .serializers import (
    ListingInputSerializer, ListingOutputSerializer,
    DemandInputSerializer, DemandOutputSerializer,
)
from .ai_engine import find_matches


class MarketplaceView(APIView):
    """Post a waste listing (sell) and get matched against real buyer demand."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        s = ListingInputSerializer(data=request.data)
        if not s.is_valid():
            return Response(s.errors, status=400)
        data = s.validated_data

        listing_dict = {
            'material_type': data['material_type'],
            'price_per_kg':  data['price_per_kg'],
            'quantity_kg':   data['quantity_kg'],
            'location':      data['location'],
        }

        # Pull all active buyer demand from the database
        demand_qs = BuyerDemand.objects.filter(is_active=True)
        demand_pool = [
            {
                'buyer_name':       d.buyer_name,
                'material_needed':  d.material_needed,
                'min_quantity_kg':  d.min_quantity_kg,
                'max_quantity_kg':  d.max_quantity_kg,
                'max_price_per_kg': d.max_price_per_kg,
                'location':         d.location,
            }
            for d in demand_qs
        ]

        try:
            result = find_matches(listing_dict, demand_pool, top_n=5)
        except Exception as e:
            return Response({'error': f'Matching failed: {str(e)}'}, status=500)

        obj = WasteListing.objects.create(
            user=request.user,
            ai_matches=result['matches'],
            **data
        )

        return Response({
            'message': 'Listing created. Matches found.',
            'result':  result,
            'id':      obj.id,
        }, status=201)

    def get(self, request):
        qs = WasteListing.objects.filter(is_active=True)
        return Response({
            'count':    qs.count(),
            'listings': ListingOutputSerializer(qs, many=True).data
        })


class BuyerDemandView(APIView):
    """Post what your factory wants to buy — adds to the matching pool for sellers."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        s = DemandInputSerializer(data=request.data)
        if not s.is_valid():
            return Response(s.errors, status=400)

        obj = BuyerDemand.objects.create(user=request.user, **s.validated_data)
        return Response({
            'message': 'Buyer demand posted. Sellers will be matched against this.',
            'demand':  DemandOutputSerializer(obj).data,
        }, status=201)

    def get(self, request):
        qs = BuyerDemand.objects.filter(is_active=True)
        return Response({
            'count':   qs.count(),
            'demands': DemandOutputSerializer(qs, many=True).data
        })