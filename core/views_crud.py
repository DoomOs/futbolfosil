"""
Vistas CRUD para el panel administrativo.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.db.models import Q
from torneos.models import Torneo, Partido, Gol, Tarjeta
from torneos.forms import TorneoForm, PartidoForm, GolForm, TarjetaForm
from torneos.utils import generar_fixture_liga
from equipos.models import Equipo, AsignacionTorneo, Jugador, TransferenciaJugador
from equipos.forms import EquipoForm, JugadorForm, AsignacionTorneoForm, TransferenciaJugadorForm
from noticias.models import Noticia
from noticias.forms import NoticiaForm
from publicidad.models import Publicidad
from publicidad.forms import PublicidadForm


# ==================== TORNEOS ====================

@login_required
def torneo_list(request):
    """Lista todos los torneos con filtros y búsqueda."""
    from django.core.paginator import Paginator
    
    torneos = Torneo.objects.all()
    
    # Filtros
    tipo = request.GET.get('tipo')
    estado = request.GET.get('estado')
    busqueda = request.GET.get('q')
    
    if tipo:
        torneos = torneos.filter(tipo=tipo)
    
    if estado == 'activo':
        torneos = torneos.filter(activo=True)
    elif estado == 'inactivo':
        torneos = torneos.filter(activo=False)
    
    if busqueda:
        torneos = torneos.filter(
            Q(nombre__icontains=busqueda) | 
            Q(descripcion__icontains=busqueda)
        )
    
    torneos = torneos.order_by('-creado_en')
    
    # Paginación
    paginator = Paginator(torneos, 20)
    page_obj = paginator.get_page(request.GET.get('page'))
    
    context = {
        'page_obj': page_obj,
        'filtro_tipo': tipo,
        'filtro_estado': estado,
        'busqueda': busqueda,
        'total_torneos': paginator.count,
    }
    return render(request, 'core/crud/torneo_list.html', context)


@login_required
def torneo_create(request):
    """Crea un nuevo torneo."""
    if request.method == 'POST':
        form = TorneoForm(request.POST)
        if form.is_valid():
            torneo = form.save()
            messages.success(request, f'Torneo "{torneo.nombre}" creado exitosamente.')
            return redirect('core:torneo_list')
    else:
        form = TorneoForm()
    return render(request, 'core/crud/torneo_form.html', {'form': form, 'action': 'Crear'})


@login_required
def torneo_edit(request, pk):
    """Edita un torneo existente."""
    torneo = get_object_or_404(Torneo, pk=pk)
    if request.method == 'POST':
        form = TorneoForm(request.POST, instance=torneo)
        if form.is_valid():
            form.save()
            messages.success(request, f'Torneo "{torneo.nombre}" actualizado.')
            return redirect('core:torneo_list')
    else:
        form = TorneoForm(instance=torneo)
    return render(request, 'core/crud/torneo_form.html', {'form': form, 'action': 'Editar', 'torneo': torneo})


@login_required
def torneo_delete(request, pk):
    """Elimina un torneo."""
    torneo = get_object_or_404(Torneo, pk=pk)
    if request.method == 'POST':
        nombre = torneo.nombre
        torneo.delete()
        messages.success(request, f'Torneo "{nombre}" eliminado.')
        return redirect('core:torneo_list')
    return render(request, 'core/crud/torneo_confirm_delete.html', {'torneo': torneo})


@login_required
def torneo_asignar_equipos(request, pk):
    """Asigna equipos a un torneo y genera fixture automáticamente."""
    torneo = get_object_or_404(Torneo, pk=pk)
    asignaciones_actuales = AsignacionTorneo.objects.filter(torneo=torneo).select_related('equipo')
    equipos_disponibles = Equipo.objects.filter(activo=True).exclude(
        id__in=asignaciones_actuales.values_list('equipo_id', flat=True)
    )
    
    if request.method == 'POST':
        equipos_ids = request.POST.getlist('equipos')
        with transaction.atomic():
            for equipo_id in equipos_ids:
                equipo = get_object_or_404(Equipo, pk=equipo_id)
                AsignacionTorneo.objects.get_or_create(
                    torneo=torneo,
                    equipo=equipo,
                    defaults={'estado': 'ACTIVO'}
                )
            messages.success(request, f'{len(equipos_ids)} equipo(s) asignado(s) al torneo.')
        return redirect('core:torneo_asignar_equipos', pk=torneo.pk)
    
    context = {
        'torneo': torneo,
        'asignaciones_actuales': asignaciones_actuales,
        'equipos_disponibles': equipos_disponibles,
    }
    return render(request, 'core/crud/torneo_asignar_equipos.html', context)


@login_required
def asignacion_delete(request, pk):
    """Elimina una asignación de equipo a torneo."""
    asignacion = get_object_or_404(AsignacionTorneo, pk=pk)
    torneo = asignacion.torneo
    
    if request.method == 'POST':
        # Verificar si el equipo tiene partidos en el torneo
        partidos_count = Partido.objects.filter(
            torneo=torneo
        ).filter(
            Q(local=asignacion) | Q(visitante=asignacion)
        ).count()
        
        if partidos_count > 0:
            messages.warning(
                request, 
                f'No se puede eliminar "{asignacion.equipo.nombre}" porque tiene {partidos_count} partido(s) registrado(s). '
                f'Cambie el estado a RETIRADO en su lugar.'
            )
        else:
            equipo_nombre = asignacion.equipo.nombre
            asignacion.delete()
            messages.success(request, f'Equipo "{equipo_nombre}" eliminado del torneo.')
        
        return redirect('core:torneo_asignar_equipos', pk=torneo.pk)
    
    return render(request, 'core/crud/asignacion_confirm_delete.html', {
        'asignacion': asignacion,
        'torneo': torneo
    })


@login_required
def torneo_generar_fixture(request, pk):
    """Genera el fixture automático según el tipo de torneo (liga o eliminación)."""
    from torneos.utils import generar_fixture_liga, generar_fixture_eliminacion
    
    torneo = get_object_or_404(Torneo, pk=pk)
    
    if request.method == 'POST':
        try:
            # Obtener parámetros del formulario
            fecha_inicio_str = request.POST.get('fecha_inicio')
            
            # Validar que la fecha no esté vacía
            if not fecha_inicio_str:
                messages.error(request, 'Debe seleccionar una fecha de inicio.')
                return render(request, 'core/crud/torneo_generar_fixture.html', {'torneo': torneo})
            
            # Convertir fecha string a datetime
            from datetime import datetime
            fecha_inicio = datetime.strptime(fecha_inicio_str, '%Y-%m-%d')
            
            # Generar fixture según tipo de torneo
            if torneo.tipo == 'ELIMINACION':
                dias_entre_rondas = int(request.POST.get('dias_entre_jornadas', 7))
                partidos = generar_fixture_eliminacion(torneo, fecha_inicio, dias_entre_rondas)
                messages.success(
                    request, 
                    f'Fixture de eliminación generado: {len(partidos)} partidos creados para la primera ronda.'
                )
            else:  # LIGA o AMISTOSO
                dias_entre_jornadas = int(request.POST.get('dias_entre_jornadas', 7))
                ida_vuelta = request.POST.get('ida_vuelta') == 'on'
                partidos = generar_fixture_liga(torneo, fecha_inicio, dias_entre_jornadas, ida_vuelta)
                messages.success(request, f'Fixture de liga generado: {len(partidos)} partidos creados.')
                
        except ValueError as e:
            messages.error(request, f'Error en el formato de fecha: {str(e)}')
        except Exception as e:
            messages.error(request, f'Error al generar fixture: {str(e)}')
        return redirect('core:torneo_asignar_equipos', pk=torneo.pk)
    
    return render(request, 'core/crud/torneo_generar_fixture.html', {'torneo': torneo})


@login_required
def torneo_eliminar_partidos(request, pk):
    """Elimina todos los partidos de un torneo para regenerar el fixture."""
    torneo = get_object_or_404(Torneo, pk=pk)
    
    if request.method == 'POST':
        # Contar partidos antes de eliminar
        partidos_count = Partido.objects.filter(torneo=torneo).count()
        
        # Eliminar todos los partidos del torneo
        Partido.objects.filter(torneo=torneo).delete()
        
        messages.success(
            request, 
            f'Se eliminaron {partidos_count} partidos del torneo "{torneo.nombre}". '
            f'Ahora puedes generar un nuevo fixture.'
        )
        return redirect('core:torneo_asignar_equipos', pk=torneo.pk)
    
    # GET: mostrar confirmación
    partidos_count = Partido.objects.filter(torneo=torneo).count()
    partidos_jugados = Partido.objects.filter(torneo=torneo, jugado=True).count()
    
    context = {
        'torneo': torneo,
        'partidos_count': partidos_count,
        'partidos_jugados': partidos_jugados,
    }
    return render(request, 'core/crud/torneo_eliminar_partidos.html', context)


# ==================== EQUIPOS ====================

@login_required
def equipo_list(request):
    """Lista todos los equipos con filtros y búsqueda."""
    from django.core.paginator import Paginator
    
    equipos = Equipo.objects.all()
    
    # Filtros
    estado = request.GET.get('estado')
    busqueda = request.GET.get('q')
    
    if estado == 'activo':
        equipos = equipos.filter(activo=True)
    elif estado == 'inactivo':
        equipos = equipos.filter(activo=False)
    
    if busqueda:
        equipos = equipos.filter(nombre__icontains=busqueda)
    
    equipos = equipos.order_by('nombre')
    
    # Paginación
    paginator = Paginator(equipos, 20)
    page_obj = paginator.get_page(request.GET.get('page'))
    
    context = {
        'page_obj': page_obj,
        'filtro_estado': estado,
        'busqueda': busqueda,
        'total_equipos': paginator.count,
    }
    return render(request, 'core/crud/equipo_list.html', context)


@login_required
def equipo_create(request):
    """Crea un nuevo equipo."""
    if request.method == 'POST':
        form = EquipoForm(request.POST, request.FILES)
        if form.is_valid():
            equipo = form.save()
            messages.success(request, f'Equipo "{equipo.nombre}" creado exitosamente.')
            return redirect('core:equipo_list')
    else:
        form = EquipoForm()
    return render(request, 'core/crud/equipo_form.html', {'form': form, 'action': 'Crear'})


@login_required
def equipo_edit(request, pk):
    """Edita un equipo existente."""
    equipo = get_object_or_404(Equipo, pk=pk)
    if request.method == 'POST':
        form = EquipoForm(request.POST, request.FILES, instance=equipo)
        if form.is_valid():
            form.save()
            messages.success(request, f'Equipo "{equipo.nombre}" actualizado.')
            return redirect('core:equipo_list')
    else:
        form = EquipoForm(instance=equipo)
    return render(request, 'core/crud/equipo_form.html', {'form': form, 'action': 'Editar', 'equipo': equipo})


@login_required
def equipo_delete(request, pk):
    """Elimina un equipo."""
    equipo = get_object_or_404(Equipo, pk=pk)
    if request.method == 'POST':
        nombre = equipo.nombre
        equipo.delete()
        messages.success(request, f'Equipo "{nombre}" eliminado.')
        return redirect('core:equipo_list')
    return render(request, 'core/crud/equipo_confirm_delete.html', {'equipo': equipo})


@login_required
def jugador_create(request, equipo_pk):
    """
    Crea un jugador y automáticamente lo asigna al equipo mediante una transferencia.
    """
    from datetime import date
    equipo = get_object_or_404(Equipo, pk=equipo_pk)
    
    if request.method == 'POST':
        jugador_form = JugadorForm(request.POST, request.FILES)
        numero = request.POST.get('numero')
        fecha_inicio = request.POST.get('fecha_inicio')
        
        if jugador_form.is_valid() and numero and fecha_inicio:
            with transaction.atomic():
                # Crear el jugador
                jugador = jugador_form.save()
                
                # Crear la transferencia automáticamente
                TransferenciaJugador.objects.create(
                    jugador=jugador,
                    equipo=equipo,
                    numero=numero,
                    fecha_inicio=fecha_inicio,
                    activo=True
                )
                
                messages.success(request, f'Jugador "{jugador.nombre}" agregado a {equipo.nombre}.')
                return redirect('core:equipo_edit', pk=equipo.pk)
        else:
            if not numero:
                messages.error(request, 'El número de camiseta es obligatorio.')
            if not fecha_inicio:
                messages.error(request, 'La fecha de inicio es obligatoria.')
    else:
        jugador_form = JugadorForm()
    
    return render(request, 'core/crud/jugador_form.html', {
        'form': jugador_form,
        'action': 'Agregar',
        'equipo': equipo,
        'today': date.today()
    })


@login_required
def jugador_edit(request, pk):
    """Edita un jugador existente (datos básicos, no la transferencia)."""
    jugador = get_object_or_404(Jugador, pk=pk)
    transferencia_actual = jugador.transferencias.filter(activo=True, fecha_fin__isnull=True).first()
    
    if request.method == 'POST':
        form = JugadorForm(request.POST, request.FILES, instance=jugador)
        if form.is_valid():
            form.save()
            messages.success(request, f'Jugador "{jugador.nombre}" actualizado.')
            if transferencia_actual:
                return redirect('core:equipo_edit', pk=transferencia_actual.equipo.pk)
            return redirect('core:equipo_list')
    else:
        form = JugadorForm(instance=jugador)
    
    return render(request, 'core/crud/jugador_form.html', {
        'form': form,
        'action': 'Editar',
        'equipo': transferencia_actual.equipo if transferencia_actual else None,
        'jugador': jugador
    })


@login_required
def jugador_delete(request, pk):
    """Elimina un jugador (y todas sus transferencias en cascada)."""
    jugador = get_object_or_404(Jugador, pk=pk)
    transferencia_actual = jugador.transferencias.filter(activo=True, fecha_fin__isnull=True).first()
    equipo = transferencia_actual.equipo if transferencia_actual else None
    
    if request.method == 'POST':
        nombre = jugador.nombre
        jugador.delete()
        messages.success(request, f'Jugador "{nombre}" eliminado.')
        if equipo:
            return redirect('core:equipo_edit', pk=equipo.pk)
        return redirect('core:equipo_list')
    
    return render(request, 'core/crud/jugador_confirm_delete.html', {
        'jugador': jugador,
        'equipo': equipo
    })


# ==================== TRANSFERENCIAS ====================

@login_required
def transferencia_list(request):
    """Lista todas las transferencias de jugadores."""
    transferencias = TransferenciaJugador.objects.all().select_related('jugador', 'equipo').order_by('-fecha_inicio')
    return render(request, 'core/crud/transferencia_list.html', {'transferencias': transferencias})


@login_required
def transferencia_create(request):
    """Crea una nueva transferencia de jugador a un equipo."""
    from datetime import date
    
    if request.method == 'POST':
        form = TransferenciaJugadorForm(request.POST)
        if form.is_valid():
            transferencia = form.save()
            messages.success(request, f'Transferencia de {transferencia.jugador.nombre} a {transferencia.equipo.nombre} creada.')
            return redirect('core:transferencia_list')
    else:
        form = TransferenciaJugadorForm(initial={'fecha_inicio': date.today(), 'activo': True})
    
    return render(request, 'core/crud/transferencia_form.html', {
        'form': form,
        'action': 'Crear',
        'jugadores_sin_equipo': Jugador.objects.filter(
            activo=True
        ).exclude(
            transferencias__activo=True,
            transferencias__fecha_fin__isnull=True
        )
    })


@login_required
def transferencia_edit(request, pk):
    """Edita una transferencia existente."""
    transferencia = get_object_or_404(TransferenciaJugador, pk=pk)
    
    if request.method == 'POST':
        form = TransferenciaJugadorForm(request.POST, instance=transferencia)
        if form.is_valid():
            form.save()
            messages.success(request, f'Transferencia actualizada.')
            return redirect('core:transferencia_list')
    else:
        form = TransferenciaJugadorForm(instance=transferencia)
    
    return render(request, 'core/crud/transferencia_form.html', {
        'form': form,
        'action': 'Editar',
        'transferencia': transferencia
    })


@login_required
def transferencia_delete(request, pk):
    """Elimina una transferencia."""
    transferencia = get_object_or_404(TransferenciaJugador, pk=pk)
    
    if request.method == 'POST':
        jugador_nombre = transferencia.jugador.nombre
        equipo_nombre = transferencia.equipo.nombre
        transferencia.delete()
        messages.success(request, f'Transferencia de {jugador_nombre} a {equipo_nombre} eliminada.')
        return redirect('core:transferencia_list')
    
    return render(request, 'core/crud/transferencia_confirm_delete.html', {'transferencia': transferencia})


# ==================== NOTICIAS ====================

@login_required
def noticia_list(request):
    """Lista todas las noticias con filtros y paginación."""
    noticias = Noticia.objects.all()
    
    # Filtros
    torneo_id = request.GET.get('torneo')
    estado = request.GET.get('estado')
    destacado = request.GET.get('destacado')
    busqueda = request.GET.get('q')
    
    if torneo_id:
        noticias = noticias.filter(torneo_id=torneo_id)
    
    if estado == 'activo':
        noticias = noticias.filter(activo=True)
    elif estado == 'inactivo':
        noticias = noticias.filter(activo=False)
    
    if destacado == 'si':
        noticias = noticias.filter(destacado=True)
    elif destacado == 'no':
        noticias = noticias.filter(destacado=False)
    
    if busqueda:
        noticias = noticias.filter(
            Q(titulo__icontains=busqueda) | 
            Q(contenido__icontains=busqueda)
        )
    
    noticias = noticias.select_related('torneo').order_by('-fecha_publicacion')
    
    # Paginación
    from django.core.paginator import Paginator
    paginator = Paginator(noticias, 20)
    page_obj = paginator.get_page(request.GET.get('page'))
    
    # Para el select de torneos
    from torneos.models import Torneo
    torneos = Torneo.objects.filter(activo=True).order_by('-fecha_inicio')
    
    context = {
        'page_obj': page_obj,
        'total_noticias': noticias.count(),
        'torneos': torneos,
        'filtro_torneo': torneo_id,
        'filtro_estado': estado,
        'filtro_destacado': destacado,
        'filtro_busqueda': busqueda,
    }
    return render(request, 'core/crud/noticia_list.html', context)


@login_required
def noticia_create(request):
    """Crea una nueva noticia."""
    if request.method == 'POST':
        form = NoticiaForm(request.POST, request.FILES)
        if form.is_valid():
            noticia = form.save()
            messages.success(request, f'Noticia "{noticia.titulo}" creada exitosamente.')
            return redirect('core:noticia_list')
    else:
        form = NoticiaForm()
    return render(request, 'core/crud/noticia_form.html', {'form': form, 'action': 'Crear'})


@login_required
def noticia_edit(request, pk):
    """Edita una noticia existente."""
    noticia = get_object_or_404(Noticia, pk=pk)
    if request.method == 'POST':
        form = NoticiaForm(request.POST, request.FILES, instance=noticia)
        if form.is_valid():
            form.save()
            messages.success(request, f'Noticia "{noticia.titulo}" actualizada.')
            return redirect('core:noticia_list')
    else:
        form = NoticiaForm(instance=noticia)
    return render(request, 'core/crud/noticia_form.html', {'form': form, 'action': 'Editar', 'noticia': noticia})


@login_required
def noticia_delete(request, pk):
    """Elimina una noticia."""
    noticia = get_object_or_404(Noticia, pk=pk)
    if request.method == 'POST':
        titulo = noticia.titulo
        noticia.delete()
        messages.success(request, f'Noticia "{titulo}" eliminada.')
        return redirect('core:noticia_list')
    return render(request, 'core/crud/noticia_confirm_delete.html', {'noticia': noticia})


# ==================== PARTIDOS Y RESULTADOS ====================

@login_required
def partido_list(request):
    """Lista todos los partidos con filtros y paginación."""
    from django.core.paginator import Paginator
    from datetime import datetime
    
    # Query base
    partidos = Partido.objects.all().select_related(
        'torneo', 'local__equipo', 'visitante__equipo'
    )
    
    # Filtros
    torneo_id = request.GET.get('torneo')
    estado = request.GET.get('estado')
    equipo = request.GET.get('equipo')
    fecha_desde = request.GET.get('fecha_desde')
    fecha_hasta = request.GET.get('fecha_hasta')
    busqueda = request.GET.get('q')
    
    if torneo_id:
        partidos = partidos.filter(torneo_id=torneo_id)
    
    if estado == 'jugado':
        partidos = partidos.filter(jugado=True)
    elif estado == 'pendiente':
        partidos = partidos.filter(jugado=False)
    
    if equipo:
        partidos = partidos.filter(
            Q(local__equipo__nombre__icontains=equipo) | 
            Q(visitante__equipo__nombre__icontains=equipo)
        )
    
    if fecha_desde:
        try:
            fecha_desde_dt = datetime.strptime(fecha_desde, '%Y-%m-%d')
            partidos = partidos.filter(fecha__gte=fecha_desde_dt)
        except ValueError:
            pass
    
    if fecha_hasta:
        try:
            fecha_hasta_dt = datetime.strptime(fecha_hasta, '%Y-%m-%d')
            partidos = partidos.filter(fecha__lte=fecha_hasta_dt)
        except ValueError:
            pass
    
    if busqueda:
        partidos = partidos.filter(
            Q(local__equipo__nombre__icontains=busqueda) | 
            Q(visitante__equipo__nombre__icontains=busqueda) |
            Q(torneo__nombre__icontains=busqueda) |
            Q(ronda__icontains=busqueda)
        )
    
    # Ordenar
    orden = request.GET.get('orden', '-fecha')
    partidos = partidos.order_by(orden)
    
    # Paginación
    paginator = Paginator(partidos, 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Datos para filtros
    torneos = Torneo.objects.filter(activo=True).order_by('-fecha_inicio')
    
    context = {
        'page_obj': page_obj,
        'torneos': torneos,
        'filtro_torneo': torneo_id,
        'filtro_estado': estado,
        'filtro_equipo': equipo,
        'filtro_fecha_desde': fecha_desde,
        'filtro_fecha_hasta': fecha_hasta,
        'busqueda': busqueda,
        'total_partidos': paginator.count,
    }
    return render(request, 'core/crud/partido_list.html', context)


@login_required
def partido_create(request):
    """Crea un nuevo partido manualmente con filtros inteligentes."""
    if request.method == 'POST':
        # Obtener datos del formulario
        torneo_id = request.POST.get('torneo')
        local_id = request.POST.get('local')
        visitante_id = request.POST.get('visitante')
        fecha = request.POST.get('fecha')
        ronda = request.POST.get('ronda')
        
        # Validaciones
        if not all([torneo_id, local_id, visitante_id, fecha, ronda]):
            messages.error(request, 'Todos los campos son obligatorios.')
        elif local_id == visitante_id:
            messages.error(request, 'El equipo local y visitante no pueden ser el mismo.')
        else:
            try:
                torneo = get_object_or_404(Torneo, pk=torneo_id)
                local = get_object_or_404(AsignacionTorneo, pk=local_id, torneo=torneo, estado='ACTIVO')
                visitante = get_object_or_404(AsignacionTorneo, pk=visitante_id, torneo=torneo, estado='ACTIVO')
                
                # Crear partido
                partido = Partido.objects.create(
                    torneo=torneo,
                    local=local,
                    visitante=visitante,
                    fecha=fecha,
                    ronda=ronda,
                    goles_local=0,
                    goles_visitante=0,
                    jugado=False,
                    activo=True
                )
                
                messages.success(request, f'Partido creado: {local.equipo.nombre} vs {visitante.equipo.nombre}')
                return redirect('core:partido_list')
            except Exception as e:
                messages.error(request, f'Error al crear partido: {str(e)}')
    
    # GET: Preparar datos para el formulario
    torneos = Torneo.objects.filter(activo=True).order_by('-fecha_inicio')
    
    # Si hay un torneo seleccionado en GET, obtener sus equipos
    torneo_seleccionado = request.GET.get('torneo')
    equipos_disponibles = []
    
    if torneo_seleccionado:
        equipos_disponibles = AsignacionTorneo.objects.filter(
            torneo_id=torneo_seleccionado,
            estado='ACTIVO'
        ).select_related('equipo').order_by('equipo__nombre')
    
    context = {
        'torneos': torneos,
        'equipos_disponibles': equipos_disponibles,
        'torneo_seleccionado': torneo_seleccionado,
    }
    
    return render(request, 'core/crud/partido_create.html', context)


@login_required
def partido_edit(request, pk):
    """Edita un partido y permite registrar resultado."""
    partido = get_object_or_404(Partido, pk=pk)
    
    if request.method == 'POST':
        # Solo actualizar goles y estado jugado
        try:
            partido.goles_local = int(request.POST.get('goles_local', 0))
            partido.goles_visitante = int(request.POST.get('goles_visitante', 0))
            partido.jugado = request.POST.get('jugado') == 'on'
            partido.activo = request.POST.get('activo') == 'on'
            partido.save()
            
            messages.success(
                request, 
                f'Resultado actualizado: {partido.local.equipo.nombre} {partido.goles_local} - '
                f'{partido.goles_visitante} {partido.visitante.equipo.nombre}'
            )
            return redirect('core:partido_list')
        except ValueError:
            messages.error(request, 'Error: los goles deben ser números válidos.')
    
    # Goles y tarjetas del partido
    goles = Gol.objects.filter(partido=partido).select_related('jugador', 'equipo__equipo')
    tarjetas = Tarjeta.objects.filter(partido=partido).select_related('jugador', 'equipo__equipo')
    
    context = {
        'partido': partido,
        'goles': goles,
        'tarjetas': tarjetas,
    }
    return render(request, 'core/crud/partido_form.html', context)


@login_required
def partido_delete(request, pk):
    """Elimina un partido si no ha sido jugado."""
    partido = get_object_or_404(Partido, pk=pk)
    
    if request.method == 'POST':
        if partido.jugado:
            messages.warning(request, 'No se puede eliminar un partido que ya fue jugado.')
            return redirect('core:partido_list')
        
        partido_str = f"{partido.local.equipo.nombre} vs {partido.visitante.equipo.nombre}"
        partido.delete()
        messages.success(request, f'Partido "{partido_str}" eliminado.')
        return redirect('core:partido_list')
    
    return render(request, 'core/crud/partido_confirm_delete.html', {'partido': partido})


@login_required
def gol_create(request, partido_pk):
    """Registra un gol en un partido."""
    partido = get_object_or_404(Partido, pk=partido_pk)
    
    # Obtener jugadores de ambos equipos (partido.local es AsignacionTorneo, no Equipo)
    jugadores_local = TransferenciaJugador.objects.filter(
        equipo=partido.local.equipo,
        activo=True,
        fecha_fin__isnull=True
    ).select_related('jugador').order_by('numero')
    
    jugadores_visitante = TransferenciaJugador.objects.filter(
        equipo=partido.visitante.equipo,
        activo=True,
        fecha_fin__isnull=True
    ).select_related('jugador').order_by('numero')
    
    if request.method == 'POST':
        # Obtener datos del formulario personalizado
        equipo_id = request.POST.get('equipo')  # ID de AsignacionTorneo
        jugador_id = request.POST.get('jugador')  # ID de Jugador
        minuto = request.POST.get('minuto')
        
        # Validar datos
        if not equipo_id or not jugador_id or not minuto:
            messages.error(request, 'Todos los campos son obligatorios.')
            return render(request, 'core/crud/gol_form.html', {
                'partido': partido,
                'jugadores_local': jugadores_local,
                'jugadores_visitante': jugadores_visitante,
            })
        
        try:
            # Obtener objetos
            asignacion = get_object_or_404(AsignacionTorneo, pk=equipo_id)
            jugador = get_object_or_404(Jugador, pk=jugador_id)
            
            # Crear gol
            gol = Gol.objects.create(
                partido=partido,
                jugador=jugador,
                equipo=asignacion,
                minuto=int(minuto)
            )
            
            # Actualizar marcador automáticamente
            if asignacion == partido.local:
                partido.goles_local += 1
            elif asignacion == partido.visitante:
                partido.goles_visitante += 1
            partido.save()
            
            messages.success(request, f'Gol de {jugador.nombre} registrado. Marcador actualizado.')
            return redirect('core:partido_edit', pk=partido.pk)
        
        except Exception as e:
            messages.error(request, f'Error al registrar gol: {str(e)}')
    
    return render(request, 'core/crud/gol_form.html', {
        'partido': partido,
        'jugadores_local': jugadores_local,
        'jugadores_visitante': jugadores_visitante,
    })


@login_required
def gol_delete(request, pk):
    """Elimina un gol y actualiza el marcador."""
    gol = get_object_or_404(Gol, pk=pk)
    partido = gol.partido
    if request.method == 'POST':
        # Actualizar marcador
        if gol.equipo == partido.local:
            partido.goles_local = max(0, partido.goles_local - 1)
        else:
            partido.goles_visitante = max(0, partido.goles_visitante - 1)
        partido.save()
        
        gol.delete()
        messages.success(request, 'Gol eliminado y marcador actualizado.')
        return redirect('core:partido_edit', pk=partido.pk)
    return render(request, 'core/crud/gol_confirm_delete.html', {'gol': gol})


@login_required
def tarjeta_create(request, partido_pk):
    """Registra una tarjeta en un partido."""
    partido = get_object_or_404(Partido, pk=partido_pk)
    
    # Obtener jugadores de ambos equipos (partido.local es AsignacionTorneo, no Equipo)
    jugadores_local = TransferenciaJugador.objects.filter(
        equipo=partido.local.equipo,
        activo=True,
        fecha_fin__isnull=True
    ).select_related('jugador').order_by('numero')
    
    jugadores_visitante = TransferenciaJugador.objects.filter(
        equipo=partido.visitante.equipo,
        activo=True,
        fecha_fin__isnull=True
    ).select_related('jugador').order_by('numero')
    
    if request.method == 'POST':
        # Obtener datos del formulario personalizado
        equipo_id = request.POST.get('equipo')  # ID de AsignacionTorneo
        jugador_id = request.POST.get('jugador')  # ID de Jugador
        tipo = request.POST.get('tipo')
        minuto = request.POST.get('minuto')
        
        # Validar datos
        if not equipo_id or not jugador_id or not tipo or not minuto:
            messages.error(request, 'Todos los campos son obligatorios.')
            return render(request, 'core/crud/tarjeta_form.html', {
                'partido': partido,
                'jugadores_local': jugadores_local,
                'jugadores_visitante': jugadores_visitante,
            })
        
        try:
            # Obtener objetos
            asignacion = get_object_or_404(AsignacionTorneo, pk=equipo_id)
            jugador = get_object_or_404(Jugador, pk=jugador_id)
            
            # Crear tarjeta
            tarjeta = Tarjeta.objects.create(
                partido=partido,
                jugador=jugador,
                equipo=asignacion,
                tipo=tipo,
                minuto=int(minuto)
            )
            
            messages.success(request, f'Tarjeta {tarjeta.get_tipo_display()} registrada para {jugador.nombre}.')
            return redirect('core:partido_edit', pk=partido.pk)
        
        except Exception as e:
            messages.error(request, f'Error al registrar tarjeta: {str(e)}')
    
    return render(request, 'core/crud/tarjeta_form.html', {
        'partido': partido,
        'jugadores_local': jugadores_local,
        'jugadores_visitante': jugadores_visitante,
    })


@login_required
def tarjeta_delete(request, pk):
    """Elimina una tarjeta."""
    tarjeta = get_object_or_404(Tarjeta, pk=pk)
    partido = tarjeta.partido
    if request.method == 'POST':
        tarjeta.delete()
        messages.success(request, 'Tarjeta eliminada.')
        return redirect('core:partido_edit', pk=partido.pk)
    return render(request, 'core/crud/tarjeta_confirm_delete.html', {'tarjeta': tarjeta})


# ==================== PUBLICIDAD ====================

@login_required
def publicidad_list(request):
    """Lista todas las publicidades."""
    publicidades = Publicidad.objects.all().order_by('orden')
    return render(request, 'core/crud/publicidad_list.html', {'publicidades': publicidades})


@login_required
def publicidad_create(request):
    """Crea una nueva publicidad."""
    if request.method == 'POST':
        form = PublicidadForm(request.POST, request.FILES)
        if form.is_valid():
            pub = form.save()
            messages.success(request, f'Publicidad "{pub.nombre}" creada exitosamente.')
            return redirect('core:publicidad_list')
    else:
        form = PublicidadForm()
    return render(request, 'core/crud/publicidad_form.html', {'form': form, 'action': 'Crear'})


@login_required
def publicidad_edit(request, pk):
    """Edita una publicidad existente."""
    publicidad = get_object_or_404(Publicidad, pk=pk)
    if request.method == 'POST':
        form = PublicidadForm(request.POST, request.FILES, instance=publicidad)
        if form.is_valid():
            form.save()
            messages.success(request, f'Publicidad "{publicidad.nombre}" actualizada.')
            return redirect('core:publicidad_list')
    else:
        form = PublicidadForm(instance=publicidad)
    return render(request, 'core/crud/publicidad_form.html', {'form': form, 'action': 'Editar', 'publicidad': publicidad})


@login_required
def publicidad_delete(request, pk):
    """Elimina una publicidad."""
    publicidad = get_object_or_404(Publicidad, pk=pk)
    if request.method == 'POST':
        nombre = publicidad.nombre
        publicidad.delete()
        messages.success(request, f'Publicidad "{nombre}" eliminada.')
        return redirect('core:publicidad_list')
    return render(request, 'core/crud/publicidad_confirm_delete.html', {'publicidad': publicidad})
