from django.shortcuts import render, get_object_or_404
from django.db.models import Count, Q
from .models import Torneo, Partido, Gol, Tarjeta
from equipos.models import AsignacionTorneo


def lista_torneos(request):
    """Lista de todos los torneos (activos primero)."""
    torneos = Torneo.objects.all().order_by('-activo', '-fecha_inicio')
    return render(request, 'torneos/lista.html', {'torneos': torneos})


def detalle_torneo(request, pk):
    """Detalle completo de un torneo con equipos, partidos y estadísticas."""
    torneo = get_object_or_404(Torneo, pk=pk)
    
    asignaciones = AsignacionTorneo.objects.filter(
        torneo=torneo, 
        estado='ACTIVO'
    ).select_related('equipo')
    
    partidos = Partido.objects.filter(
        torneo=torneo
    ).select_related(
        'local__equipo', 
        'visitante__equipo'
    ).order_by('fecha')
    
    # Top goleadores del torneo
    # TODO: Actualizar para usar el sistema de transferencias
    goleadores = []
    # goleadores = Gol.objects.filter(
    #     partido__torneo=torneo
    # ).values(
    #     'jugador__nombre'
    # ).annotate(
    #     total=Count('id')
    # ).order_by('-total')[:10]
    
    # Noticias del torneo
    noticias = torneo.noticias.filter(activo=True).order_by('-fecha_publicacion')[:5]
    
    context = {
        'torneo': torneo,
        'asignaciones': asignaciones,
        'partidos': partidos,
        'goleadores': goleadores,
        'noticias': noticias,
    }
    return render(request, 'torneos/detalle.html', context)


def fixture_torneo(request, pk):
    """Partial HTMX: Retorna fixture del torneo seleccionado."""
    torneo = get_object_or_404(Torneo, pk=pk)
    partidos = Partido.objects.filter(
        torneo=torneo
    ).select_related(
        'local__equipo', 
        'visitante__equipo'
    ).order_by('fecha')
    
    return render(request, 'torneos/partials/_fixture.html', {
        'torneo': torneo,
        'partidos': partidos
    })
