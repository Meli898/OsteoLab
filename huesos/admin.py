from django.contrib import admin

from .models import Esqueleto, Hueso, ItemEsqueleto


@admin.register(Hueso)
class HuesoAdmin(admin.ModelAdmin):
    list_display = ("nombre", "nombre_latin", "region")
    list_filter = ("region",)
    search_fields = ("nombre", "nombre_latin")


@admin.register(Esqueleto)
class EsqueletoAdmin(admin.ModelAdmin):
    list_display = ("nombre", "owner", "creado")


@admin.register(ItemEsqueleto)
class ItemEsqueletoAdmin(admin.ModelAdmin):
    list_display = ("esqueleto", "hueso", "x", "y")
