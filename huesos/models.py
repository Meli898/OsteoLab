from django.contrib.auth.models import User
from django.db import models


class Hueso(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    nombre_latin = models.CharField(max_length=150)
    region = models.CharField(max_length=50)
    descripcion = models.TextField(blank=True)
    # Posición de referencia en el lienzo SVG (viewBox 0 0 300 620)
    pos_x = models.FloatField(default=150)
    pos_y = models.FloatField(default=300)
    rotacion = models.FloatField(default=0)

    class Meta:
        ordering = ["region", "nombre"]

    def __str__(self):
        return self.nombre


class Esqueleto(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="esqueletos")
    nombre = models.CharField(max_length=100)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-creado"]

    def __str__(self):
        return self.nombre


class ItemEsqueleto(models.Model):
    esqueleto = models.ForeignKey(Esqueleto, on_delete=models.CASCADE, related_name="items")
    hueso = models.ForeignKey(Hueso, on_delete=models.PROTECT)
    x = models.FloatField()
    y = models.FloatField()
    rotacion = models.FloatField(default=0)

    def __str__(self):
        return f"{self.hueso} en {self.esqueleto}"
