from django.contrib import admin
from .models import Equipo, AsignacionTorneo, Jugador, TransferenciaJugador


@admin.register(Equipo)
class EquipoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'fundacion', 'activo')
    list_filter = ('activo',)
    search_fields = ('nombre', 'descripcion')


@admin.register(AsignacionTorneo)
class AsignacionTorneoAdmin(admin.ModelAdmin):
    list_display = ('equipo', 'torneo', 'estado', 'fecha_asignacion', 'fecha_retiro')
    list_filter = ('estado', 'torneo')
    search_fields = ('equipo__nombre', 'torneo__nombre')


@admin.register(Jugador)
class JugadorAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'posicion', 'activo', 'get_equipo_actual', 'get_numero_actual')
    list_filter = ('activo', 'posicion')
    search_fields = ('nombre',)
    
    def get_equipo_actual(self, obj):
        equipo = obj.equipo_actual()
        return equipo.nombre if equipo else 'Sin equipo'
    get_equipo_actual.short_description = 'Equipo Actual'
    
    def get_numero_actual(self, obj):
        numero = obj.numero_actual()
        return f'#{numero}' if numero else '-'
    get_numero_actual.short_description = 'Número'


@admin.register(TransferenciaJugador)
class TransferenciaJugadorAdmin(admin.ModelAdmin):
    list_display = ('jugador', 'equipo', 'numero', 'fecha_inicio', 'fecha_fin', 'activo')
    list_filter = ('activo', 'equipo', 'fecha_inicio')
    search_fields = ('jugador__nombre', 'equipo__nombre')
    date_hierarchy = 'fecha_inicio'
