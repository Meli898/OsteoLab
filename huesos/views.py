from django.contrib.auth.models import User
from django.views.generic import TemplateView
from guardian.shortcuts import assign_perm, get_objects_for_user
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Esqueleto, Hueso
from .permissions import EsqueletoPermission
from .serializers import (
    EsqueletoSerializer,
    HuesoSerializer,
    ItemEsqueletoSerializer,
    RegistroSerializer,
)

PERMISOS_COMPARTIR = ("ver", "editar")


class IndexView(TemplateView):
    template_name = "index.html"


class RegistroView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegistroSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response({
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "username": user.username,
        }, status=status.HTTP_201_CREATED)


class HuesoViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = HuesoSerializer

    def get_queryset(self):
        qs = Hueso.objects.all()
        region = self.request.query_params.get("region")
        if region:
            qs = qs.filter(region__iexact=region)
        return qs


class EsqueletoViewSet(viewsets.ModelViewSet):
    serializer_class = EsqueletoSerializer
    permission_classes = [IsAuthenticated, EsqueletoPermission]

    def get_queryset(self):
        # Solo los esqueletos sobre los que el usuario tiene permiso de ver
        return get_objects_for_user(
            self.request.user,
            "huesos.view_esqueleto",
            klass=Esqueleto,
            accept_global_perms=False,
        ).prefetch_related("items__hueso")

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)
        esqueleto = serializer.instance
        for accion in ("view", "change", "delete"):
            assign_perm(f"huesos.{accion}_esqueleto", self.request.user, esqueleto)

    @action(detail=True, methods=["get", "post"])
    def items(self, request, pk=None):
        esqueleto = self.get_object()
        if request.method == "GET":
            return Response(ItemEsqueletoSerializer(esqueleto.items.all(), many=True).data)

        serializer = ItemEsqueletoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(esqueleto=esqueleto)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def compartir(self, request, pk=None):
        esqueleto = self.get_object()
        if esqueleto.owner != request.user:
            return Response({"detail": "Solo el dueño puede compartir."}, status=status.HTTP_403_FORBIDDEN)

        username = request.data.get("username")
        permiso = request.data.get("permiso", "ver")
        if permiso not in PERMISOS_COMPARTIR:
            return Response({"detail": "permiso debe ser 'ver' o 'editar'"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            otro = User.objects.get(username=username)
        except User.DoesNotExist:
            return Response({"detail": "Usuario no encontrado"}, status=status.HTTP_404_NOT_FOUND)

        assign_perm("huesos.view_esqueleto", otro, esqueleto)
        if permiso == "editar":
            assign_perm("huesos.change_esqueleto", otro, esqueleto)

        return Response({"detail": f"Compartido con {otro.username} ({permiso})"})
