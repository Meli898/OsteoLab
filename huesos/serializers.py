from django.contrib.auth import password_validation
from django.contrib.auth.models import User
from rest_framework import serializers

from .models import Esqueleto, Hueso, ItemEsqueleto


class RegistroSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, trim_whitespace=False)

    class Meta:
        model = User
        fields = ["username", "password"]

    def validate_password(self, value):
        user = User(username=self.initial_data.get("username", ""))
        password_validation.validate_password(value, user=user)
        return value

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class HuesoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hueso
        fields = ["id", "nombre", "nombre_latin", "region", "descripcion", "pos_x", "pos_y", "rotacion"]


class ItemEsqueletoSerializer(serializers.ModelSerializer):
    hueso = serializers.PrimaryKeyRelatedField(queryset=Hueso.objects.all())
    hueso_nombre = serializers.CharField(source="hueso.nombre", read_only=True)

    class Meta:
        model = ItemEsqueleto
        fields = ["id", "hueso", "hueso_nombre", "x", "y", "rotacion"]


class EsqueletoSerializer(serializers.ModelSerializer):
    owner = serializers.StringRelatedField(read_only=True)
    items = ItemEsqueletoSerializer(many=True, read_only=True)

    class Meta:
        model = Esqueleto
        fields = ["id", "nombre", "owner", "creado", "items"]
