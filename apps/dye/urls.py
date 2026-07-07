from django.urls import path
from .views import DyeFormulaView

urlpatterns = [
    path('formula/', DyeFormulaView.as_view(), name='dye-formula'),
]