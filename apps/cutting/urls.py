from django.urls import path
from .views import CuttingOptimizeView

urlpatterns = [
    path('optimize/', CuttingOptimizeView.as_view(), name='cutting-optimize'),
]