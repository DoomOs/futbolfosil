from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q, Sum
from torneos.models import Torneo, Partido, Gol, Tarjeta, Lesion
from torneos.utils import calcular_tabla_posiciones
from equipos.models import AsignacionTorneo, Jugador, Equipo
from noticias.models import Noticia
from publicidad.models import Publicidad


def landing(request):
    """
    Landing page moderna con hero section, stats, torneos destacados,
    próximos partidos, tabla de posiciones, goleadores y noticias.
    """
    from datetime import datetime, timedelta
    from django.utils import timezone
    
    torneos_portada = Torneo.objects.filter(mostrar_en_portada=True, activo=True)
    torneo_id = request.GET.get('torneo')
    
    # Seleccionar torneo activo
    if torneo_id:
        torneo_sel = Torneo.objects.filter(pk=torneo_id, activo=True).first()
    else:
        torneo_sel = torneos_portada.first()
    
    # Estadísticas generales
    total_equipos = Equipo.objects.filter(activo=True).count()
    total_partidos = Partido.objects.filter(jugado=True).count()
    total_goles = Gol.objects.count()
    
    # Último partido jugado (global)
    ultimo_partido = Partido.objects.filter(
        jugado=True,
        activo=True
    ).select_related('local__equipo', 'visitante__equipo', 'torneo').order_by('-fecha').first()
    
    # Próximos partidos (próximos 5)
    ahora = timezone.now()
    proximos_partidos = Partido.objects.filter(
        jugado=False,
        activo=True,
        fecha__gte=ahora
    ).select_related('local__equipo', 'visitante__equipo', 'torneo').order_by('fecha')[:5]
    
    # Calcular días hasta cada partido
    for partido in proximos_partidos:
        dias_hasta = (partido.fecha.date() - ahora.date()).days
        if dias_hasta == 0:
            partido.tiempo_texto = "Hoy"
        elif dias_hasta == 1:
            partido.tiempo_texto = "Mañana"
        else:
            partido.tiempo_texto = f"En {dias_hasta} días"
    
    # Datos del torneo seleccionado
    partidos_proximos = []
    goleadores = []
    tabla_posiciones = []
    
    if torneo_sel:
        partidos_proximos = Partido.objects.filter(
            torneo=torneo_sel, 
            jugado=False, 
            activo=True
        ).select_related('local__equipo', 'visitante__equipo').order_by('fecha')[:10]
        
        # Top goleadores del torneo - usando el sistema de transferencias
        goleadores = []
        goles_torneo = Gol.objects.filter(
            partido__torneo=torneo_sel
        ).select_related('jugador').values('jugador__id', 'jugador__nombre').annotate(
            total=Count('id')
        ).order_by('-total')[:10]
        
        # Para cada goleador, obtener su equipo actual
        for gol_data in goles_torneo:
            jugador = Jugador.objects.get(pk=gol_data['jugador__id'])
            equipo_actual = jugador.equipo_actual()
            goleadores.append({
                'jugador__nombre': gol_data['jugador__nombre'],
                'equipo_nombre': equipo_actual.nombre if equipo_actual else 'Sin equipo',
                'total': gol_data['total']
            })
        
        # Tabla de posiciones calculada
        tabla_posiciones = calcular_tabla_posiciones(torneo_sel)
    
    # Noticias y publicidades
    noticias_destacadas = Noticia.objects.filter(
        destacado=True, 
        activo=True
    ).order_by('-fecha_publicacion')[:6]
    
    publicidades_activas = Publicidad.objects.filter(activo=True).order_by('orden')[:12]
    
    # Combinar noticias y publicidad para el carrusel
    carrusel_items = []
    
    # Agregar noticias al carrusel
    for noticia in noticias_destacadas:
        carrusel_items.append({
            'tipo': 'noticia',
            'titulo': noticia.titulo,
            'descripcion': noticia.contenido[:200] + '...' if len(noticia.contenido) > 200 else noticia.contenido,
            'imagen': noticia.imagen.url if noticia.imagen else None,
            'link': f'/noticias/{noticia.id}/',
            'fecha': noticia.fecha_publicacion
        })
    
    # Agregar publicidades al carrusel
    for publicidad in publicidades_activas[:6]:  # Limitar a 6 para balancear
        carrusel_items.append({
            'tipo': 'publicidad',
            'titulo': publicidad.nombre,
            'descripcion': publicidad.descripcion or 'Patrocinador oficial',
            'imagen': publicidad.imagen.url if publicidad.imagen else None,
            'link': publicidad.link or '#',
            'fecha': None
        })
    
    # Mezclar items para variedad (opcional)
    import random
    random.shuffle(carrusel_items)
    
    context = {
        'torneos_portada': torneos_portada,
        'torneo_sel': torneo_sel,
        'total_equipos': total_equipos,
        'total_partidos': total_partidos,
        'total_goles': total_goles,
        'ultimo_partido': ultimo_partido,
        'proximos_partidos': proximos_partidos,
        'partidos_proximos': partidos_proximos,
        'goleadores': goleadores,
        'tabla_posiciones': tabla_posiciones,
        'noticias_destacadas': noticias_destacadas,
        'publicidades_activas': publicidades_activas,
        'carrusel_items': carrusel_items,
    }
    return render(request, 'core/landing.html', context)


@login_required
def panel(request):
    """Panel administrativo privado con métricas avanzadas."""
    from equipos.models import Equipo
    from noticias.models import Noticia
    from django.utils import timezone
    from datetime import timedelta
    
    # Stats básicos
    torneos_recientes = Torneo.objects.all().order_by('-creado_en')[:10]
    partidos_pendientes = Partido.objects.filter(jugado=False).select_related('torneo', 'local__equipo', 'visitante__equipo').order_by('fecha')[:10]
    total_equipos = Equipo.objects.filter(activo=True).count()
    total_noticias = Noticia.objects.filter(activo=True).count()
    total_torneos = Torneo.objects.filter(activo=True).count()
    total_jugadores = Jugador.objects.filter(activo=True).count()
    
    # Top 5 Goleadores Globales (sistema transferencias)
    top_goleadores = []
    goles_globales = Gol.objects.select_related('jugador').values(
        'jugador__id', 'jugador__nombre', 'jugador__foto'
    ).annotate(
        total_goles=Count('id')
    ).order_by('-total_goles')[:5]
    
    for gol_data in goles_globales:
        jugador = Jugador.objects.get(pk=gol_data['jugador__id'])
        equipo_actual = jugador.equipo_actual()
        top_goleadores.append({
            'nombre': gol_data['jugador__nombre'],
            'foto': gol_data['jugador__foto'],
            'equipo': equipo_actual.nombre if equipo_actual else 'Sin equipo',
            'escudo': equipo_actual.escudo if equipo_actual else None,
            'goles': gol_data['total_goles']
        })
    
    # Equipos con más tarjetas (rojas + amarillas)
    # Nota: Tarjeta.equipo apunta a AsignacionTorneo, no a Equipo directamente
    equipos_tarjetas = []
    tarjetas_query = Tarjeta.objects.select_related(
        'equipo__equipo'  # AsignacionTorneo -> Equipo
    ).values(
        'equipo__equipo__id', 'equipo__equipo__nombre', 'equipo__equipo__escudo'
    ).annotate(
        total_tarjetas=Count('id'),
        rojas=Count('id', filter=Q(tipo='roja')),
        amarillas=Count('id', filter=Q(tipo='amarilla'))
    ).order_by('-total_tarjetas')[:5]
    
    for tarjeta_data in tarjetas_query:
        equipos_tarjetas.append({
            'nombre': tarjeta_data['equipo__equipo__nombre'],
            'escudo': tarjeta_data['equipo__equipo__escudo'],
            'total': tarjeta_data['total_tarjetas'],
            'rojas': tarjeta_data['rojas'],
            'amarillas': tarjeta_data['amarillas']
        })
    
    # Partidos de esta semana (próximos 7 días)
    ahora = timezone.now()
    fin_semana = ahora + timedelta(days=7)
    partidos_semana = Partido.objects.filter(
        fecha__gte=ahora,
        fecha__lte=fin_semana,
        jugado=False,
        activo=True
    ).select_related('torneo', 'local__equipo', 'visitante__equipo').order_by('fecha')[:8]
    
    # Calcular días hasta cada partido
    for partido in partidos_semana:
        dias = (partido.fecha.date() - ahora.date()).days
        if dias == 0:
            partido.dias_texto = "Hoy"
        elif dias == 1:
            partido.dias_texto = "Mañana"
        else:
            partido.dias_texto = f"En {dias} días"
    
    context = {
        'torneos_recientes': torneos_recientes,
        'partidos_pendientes': partidos_pendientes,
        'total_equipos': total_equipos,
        'total_noticias': total_noticias,
        'total_torneos': total_torneos,
        'total_jugadores': total_jugadores,
        'top_goleadores': top_goleadores,
        'equipos_tarjetas': equipos_tarjetas,
        'partidos_semana': partidos_semana,
    }
    return render(request, 'core/panel.html', context)
