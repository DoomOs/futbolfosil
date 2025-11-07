"""
Utilidades para generar fixtures y manejar lógica de torneos.
"""
from datetime import datetime, timedelta
from typing import List
from equipos.models import AsignacionTorneo
from torneos.models import Partido


def generar_fixture_liga(torneo, fecha_inicio: datetime, dias_entre_jornadas: int = 7, ida_vuelta: bool = True):
    """
    Genera fixture para torneo tipo liga con algoritmo round-robin.
    Soporta número impar de equipos (con BYE automático).
    
    Args:
        torneo: Instancia del torneo
        fecha_inicio: Fecha del primer partido
        dias_entre_jornadas: Días entre cada jornada
        ida_vuelta: Si es True, genera ida y vuelta
    
    Returns:
        List de objetos Partido creados
    """
    asignaciones = list(
        AsignacionTorneo.objects.filter(torneo=torneo, estado='ACTIVO').select_related('equipo')
    )
    
    if len(asignaciones) < 2:
        raise ValueError("Se necesitan al menos 2 equipos para generar fixture")
    
    # Si hay número impar, agregar BYE (None)
    equipos = asignaciones[:]
    if len(equipos) % 2 != 0:
        equipos.append(None)
    
    num_equipos = len(equipos)
    num_jornadas = num_equipos - 1
    partidos_creados = []
    
    # Generar ida (y opcionalmente vuelta)
    for vuelta in range(2 if ida_vuelta else 1):
        equipos_rotacion = equipos[:]
        
        for jornada in range(num_jornadas):
            fecha_jornada = fecha_inicio + timedelta(days=(jornada + vuelta * num_jornadas) * dias_entre_jornadas)
            ronda_nombre = f"Jornada {jornada + 1 + vuelta * num_jornadas}"
            
            # Emparejar equipos
            for i in range(num_equipos // 2):
                equipo_a = equipos_rotacion[i]
                equipo_b = equipos_rotacion[num_equipos - 1 - i]
                
                # Saltar si alguno es BYE
                if equipo_a is None or equipo_b is None:
                    continue
                
                # En la vuelta, invertir local y visitante
                if vuelta == 0:
                    local, visitante = equipo_a, equipo_b
                else:
                    local, visitante = equipo_b, equipo_a
                
                partido = Partido.objects.create(
                    torneo=torneo,
                    local=local,
                    visitante=visitante,
                    fecha=fecha_jornada,
                    ronda=ronda_nombre,
                    jugado=False,
                    activo=True
                )
                partidos_creados.append(partido)
            
            # Rotar equipos (algoritmo round-robin)
            # Mantener el primero fijo, rotar el resto
            equipos_rotacion = [equipos_rotacion[0]] + [equipos_rotacion[-1]] + equipos_rotacion[1:-1]
    
    return partidos_creados


def generar_fixture_eliminacion(torneo, fecha_inicio: datetime, dias_entre_rondas: int = 7):
    """
    Genera fixture para torneo de eliminación directa (copa/playoff).
    Crea cuadro de eliminatorias con potencia de 2 (4, 8, 16, 32 equipos).
    Si el número de equipos no es potencia de 2, algunos equipos avanzan automáticamente.
    
    Args:
        torneo: Instancia del torneo
        fecha_inicio: Fecha de la primera ronda
        dias_entre_rondas: Días entre cada ronda eliminatoria
    
    Returns:
        List de objetos Partido creados
    """
    import math
    
    asignaciones = list(
        AsignacionTorneo.objects.filter(torneo=torneo, estado='ACTIVO').select_related('equipo')
    )
    
    if len(asignaciones) < 2:
        raise ValueError("Se necesitan al menos 2 equipos para generar fixture de eliminación")
    
    num_equipos = len(asignaciones)
    
    # Calcular la potencia de 2 más cercana (hacia arriba)
    num_partidos_ronda1 = 2 ** math.ceil(math.log2(num_equipos))
    num_byes = num_partidos_ronda1 - num_equipos  # Equipos que avanzan automáticamente
    
    partidos_creados = []
    
    # Primera ronda (octavos, cuartos, etc.)
    ronda_actual = 1
    ronda_nombre_map = {
        2: "Final",
        4: "Semifinal",
        8: "Cuartos de Final",
        16: "Octavos de Final",
        32: "Dieciseisavos de Final"
    }
    
    # Determinar nombre de la primera ronda
    ronda_nombre = ronda_nombre_map.get(num_partidos_ronda1 // 2, f"Ronda {ronda_actual}")
    
    # Emparejar equipos para la primera ronda
    # Los equipos con BYE se emparejan con None
    equipos_ronda = asignaciones[:num_equipos - num_byes]  # Equipos que juegan
    
    fecha_ronda = fecha_inicio
    partido_num = 1
    
    # Generar partidos de la primera ronda
    for i in range(0, len(equipos_ronda), 2):
        if i + 1 < len(equipos_ronda):
            local = equipos_ronda[i]
            visitante = equipos_ronda[i + 1]
            
            partido = Partido.objects.create(
                torneo=torneo,
                local=local,
                visitante=visitante,
                fecha=fecha_ronda,
                ronda=f"{ronda_nombre} - Partido {partido_num}",
                jugado=False,
                activo=True
            )
            partidos_creados.append(partido)
            partido_num += 1
    
    # Calcular número total de rondas
    num_rondas_totales = int(math.log2(num_partidos_ronda1 // 2)) + 1
    
    # Generar placeholders para rondas siguientes
    num_partidos_siguiente = len(equipos_ronda) // 2
    
    for ronda in range(2, num_rondas_totales + 1):
        fecha_ronda = fecha_inicio + timedelta(days=ronda * dias_entre_rondas)
        ronda_nombre = ronda_nombre_map.get(num_partidos_siguiente, f"Ronda {ronda}")
        
        # Crear partidos "vacíos" (sin equipos asignados) para rondas siguientes
        # En la práctica, estos se crearían después de que se jueguen las rondas anteriores
        # Por ahora, solo generamos la primera ronda con equipos reales
        
        num_partidos_siguiente //= 2
    
    return partidos_creados


def calcular_tabla_posiciones(torneo):
    """
    Calcula la tabla de posiciones de un torneo basado en partidos jugados.
    
    Returns:
        List de dict con estadísticas por equipo
    """
    asignaciones = AsignacionTorneo.objects.filter(torneo=torneo, estado='ACTIVO').select_related('equipo')
    partidos = Partido.objects.filter(torneo=torneo, jugado=True)
    
    # Obtener reglas del torneo
    reglas = torneo.reglas or {}
    puntos_victoria = reglas.get('puntos_victoria', 3)
    puntos_empate = reglas.get('puntos_empate', 1)
    
    # Inicializar estadísticas
    tabla = {}
    for asig in asignaciones:
        tabla[asig.id] = {
            'asignacion': asig,
            'equipo': asig.equipo,
            'pj': 0,  # Partidos jugados
            'pg': 0,  # Partidos ganados
            'pe': 0,  # Partidos empatados
            'pp': 0,  # Partidos perdidos
            'gf': 0,  # Goles a favor
            'gc': 0,  # Goles en contra
            'dg': 0,  # Diferencia de goles
            'pts': 0  # Puntos
        }
    
    # Procesar partidos
    for partido in partidos:
        local_id = partido.local.id
        visitante_id = partido.visitante.id
        
        if local_id not in tabla or visitante_id not in tabla:
            continue
        
        tabla[local_id]['pj'] += 1
        tabla[visitante_id]['pj'] += 1
        
        tabla[local_id]['gf'] += partido.goles_local
        tabla[local_id]['gc'] += partido.goles_visitante
        
        tabla[visitante_id]['gf'] += partido.goles_visitante
        tabla[visitante_id]['gc'] += partido.goles_local
        
        # Determinar resultado
        if partido.goles_local > partido.goles_visitante:
            tabla[local_id]['pg'] += 1
            tabla[local_id]['pts'] += puntos_victoria
            tabla[visitante_id]['pp'] += 1
        elif partido.goles_local < partido.goles_visitante:
            tabla[visitante_id]['pg'] += 1
            tabla[visitante_id]['pts'] += puntos_victoria
            tabla[local_id]['pp'] += 1
        else:
            tabla[local_id]['pe'] += 1
            tabla[visitante_id]['pe'] += 1
            tabla[local_id]['pts'] += puntos_empate
            tabla[visitante_id]['pts'] += puntos_empate
    
    # Calcular diferencia de goles
    for stats in tabla.values():
        stats['dg'] = stats['gf'] - stats['gc']
    
    # Ordenar: puntos > diferencia goles > goles a favor
    tabla_lista = sorted(
        tabla.values(),
        key=lambda x: (x['pts'], x['dg'], x['gf']),
        reverse=True
    )
    
    return tabla_lista


def obtener_goleadores(torneo, limit=10):
    """
    Obtiene los máximos goleadores de un torneo.
    """
    from django.db.models import Count
    from torneos.models import Gol
    from equipos.models import Jugador
    
    goles_torneo = Gol.objects.filter(
        partido__torneo=torneo
    ).values(
        'jugador__id',
        'jugador__nombre'
    ).annotate(
        total_goles=Count('id')
    ).order_by('-total_goles')[:limit]
    
    # Agregar equipo actual para cada jugador
    goleadores = []
    for gol_data in goles_torneo:
        jugador = Jugador.objects.get(pk=gol_data['jugador__id'])
        equipo_actual = jugador.equipo_actual()
        goleadores.append({
            'jugador__nombre': gol_data['jugador__nombre'],
            'equipo_nombre': equipo_actual.nombre if equipo_actual else 'Sin equipo',
            'total_goles': gol_data['total_goles']
        })
    
    return goleadores
