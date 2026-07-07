from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import RegisterView, LoginView, ProfileView, LogoutView
from django.http import JsonResponse
def home(request):
    return JsonResponse({
        "message": "ReFabric AI API Running Successfully"
    })
urlpatterns = [
    path('register/', RegisterView.as_view(),  name='auth-register'),
    path('login/',    LoginView.as_view(),     name='auth-login'),
    path('logout/',   LogoutView.as_view(),    name='auth-logout'),
    path('profile/',  ProfileView.as_view(),   name='auth-profile'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token-refresh'),
    path('', home),
]
