from django.urls import path
from .views import MarketplaceView, BuyerDemandView

urlpatterns = [
    path('listings/', MarketplaceView.as_view(), name='marketplace-listings'),
    path('demand/',   BuyerDemandView.as_view(), name='marketplace-demand'),
]