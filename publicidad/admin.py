from django.contrib import admin
from .models import Publicidad


@admin.register(Publicidad)
class PublicidadAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'tipo', 'activo', 'orden')
    list_filter = ('activo', 'tipo')
    search_fields = ('nombre',)
