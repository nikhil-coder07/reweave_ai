from django.contrib import admin
from django.urls import path, include
from django.shortcuts import render

def home(request):
    return render(request, 'index.html')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home, name='home'),
    path('api/auth/', include('apps.accounts.urls')),
    path('api/waste/', include('apps.waste.urls')),
    path('api/cutting/', include('apps.cutting.urls')),
    path('api/dye/', include('apps.dye.urls')),
    path('api/marketplace/', include('apps.marketplace.urls')),
    path('api/analytics/', include('apps.analytics.urls')),
]