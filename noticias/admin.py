from django.contrib import admin
from .models import Noticia


@admin.register(Noticia)
class NoticiaAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'torneo', 'fecha_publicacion', 'activo', 'destacado')
    list_filter = ('activo', 'destacado', 'fecha_publicacion')
    search_fields = ('titulo', 'contenido')
    date_hierarchy = 'fecha_publicacion'
