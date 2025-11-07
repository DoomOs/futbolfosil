from django.shortcuts import render, get_object_or_404
from django.db.models import Count, Q
from .models import Equipo, Jugador, TransferenciaJugador


def lista_equipos(request):
    """Lista de equipos activos."""
    equipos = Equipo.objects.filter(activo=True).order_by('nombre')
    return render(request, 'equipos/lista.html', {'equipos': equipos})


def detalle_equipo(request, pk):
    """Detalle de un equipo con su plantilla de jugadores actual y estadísticas."""
    from torneos.models import Gol, Tarjeta, Parada
    
    equipo = get_object_or_404(Equipo, pk=pk)
    
    # Obtener jugadores activos en este equipo
    transferencias_activas = TransferenciaJugador.objects.filter(
        equipo=equipo,
        activo=True,
        fecha_fin__isnull=True
    ).select_related('jugador').order_by('numero')
    
    # Obtener asignaciones del equipo para filtrar estadísticas
    asignaciones_equipo = equipo.asignaciones.values_list('id', flat=True)
    
    # Construir lista de jugadores con estadísticas
    jugadores_stats = []
    for trans in transferencias_activas:
        jugador = trans.jugador
        
        # Contar goles
        goles = Gol.objects.filter(jugador=jugador).count()
        
        # Contar tarjetas del jugador cuando estaba en ESTE equipo
        amarillas = Tarjeta.objects.filter(
            jugador=jugador,
            tipo='amarilla',
            equipo__id__in=asignaciones_equipo
        ).count()
        
        rojas = Tarjeta.objects.filter(
            jugador=jugador,
            tipo='roja',
            equipo__id__in=asignaciones_equipo
        ).count()
        
        # Contar paradas (solo para porteros)
        paradas = 0
        if jugador.posicion == 'portero':
            paradas = Parada.objects.filter(jugador=jugador).count()
        
        jugadores_stats.append({
            'jugador': jugador,
            'numero': trans.numero,
            'goles': goles,
            'amarillas': amarillas,
            'rojas': rojas,
            'paradas': paradas,
        })
    
    # Ordenar por posición: porteros, defensas, medios, delanteros
    posicion_orden = {'portero': 1, 'defensa': 2, 'medio': 3, 'delantero': 4}
    jugadores_stats.sort(key=lambda x: (posicion_orden.get(x['jugador'].posicion, 5), x['numero']))
    
    context = {
        'equipo': equipo,
        'jugadores_stats': jugadores_stats,
    }
    return render(request, 'equipos/detalle.html', context)
