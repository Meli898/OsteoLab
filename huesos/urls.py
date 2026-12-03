from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .views import EsqueletoViewSet, HuesoViewSet, RegistroView

router = DefaultRouter()
router.register("huesos", HuesoViewSet, basename="hueso")
router.register("esqueletos", EsqueletoViewSet, basename="esqueleto")

urlpatterns = [
    path("auth/register/", RegistroView.as_view(), name="auth-register"),
    path("auth/token/", TokenObtainPairView.as_view(), name="token-obtain-pair"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    path("", include(router.urls)),
]
