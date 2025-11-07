from django.contrib import admin
from .models import Torneo, Partido, Gol, Tarjeta, Lesion, Parada


@admin.register(Torneo)
class TorneoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'tipo', 'fecha_inicio', 'activo', 'mostrar_en_portada')
    list_filter = ('activo', 'mostrar_en_portada', 'tipo')
    search_fields = ('nombre', 'descripcion')
    date_hierarchy = 'fecha_inicio'


@admin.register(Partido)
class PartidoAdmin(admin.ModelAdmin):
    list_display = ('torneo', 'local', 'visitante', 'fecha', 'goles_local', 'goles_visitante', 'jugado')
    list_filter = ('jugado', 'torneo', 'fecha')
    search_fields = ('local__equipo__nombre', 'visitante__equipo__nombre')
    date_hierarchy = 'fecha'


@admin.register(Gol)
class GolAdmin(admin.ModelAdmin):
    list_display = ('jugador', 'partido', 'minuto')
    list_filter = ('partido__torneo',)
    search_fields = ('jugador__nombre',)


@admin.register(Tarjeta)
class TarjetaAdmin(admin.ModelAdmin):
    list_display = ('jugador', 'tipo', 'partido', 'minuto')
    list_filter = ('tipo', 'partido__torneo')
    search_fields = ('jugador__nombre',)


@admin.register(Lesion)
class LesionAdmin(admin.ModelAdmin):
    list_display = ('jugador', 'partido', 'fecha_lesion', 'descripcion')
    list_filter = ('fecha_lesion',)
    search_fields = ('jugador__nombre', 'descripcion')


@admin.register(Parada)
class ParadaAdmin(admin.ModelAdmin):
    list_display = ('jugador', 'partido', 'minuto', 'tipo')
    list_filter = ('tipo', 'partido__torneo')
    search_fields = ('jugador__nombre',)
