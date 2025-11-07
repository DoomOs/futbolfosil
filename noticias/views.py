from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Noticia
from torneos.models import Torneo


def lista_noticias(request):
    """Lista de noticias activas con filtros y búsqueda."""
    noticias_query = Noticia.objects.filter(activo=True).order_by('-fecha_publicacion')
    
    # Filtro por búsqueda
    search_query = request.GET.get('q', '')
    if search_query:
        noticias_query = noticias_query.filter(
            Q(titulo__icontains=search_query) | 
            Q(contenido__icontains=search_query)
        )
    
    # Filtro por torneo
    torneo_id = request.GET.get('torneo', '')
    if torneo_id:
        noticias_query = noticias_query.filter(torneo_id=torneo_id)
    
    # Filtro solo destacadas
    if request.GET.get('destacadas'):
        noticias_query = noticias_query.filter(destacado=True)
    
    # Paginación
    paginator = Paginator(noticias_query, 12)  # 12 noticias por página
    page_number = request.GET.get('page')
    noticias = paginator.get_page(page_number)
    
    # Noticias destacadas para el hero (primera destacada)
    noticias_destacadas = Noticia.objects.filter(activo=True, destacado=True).order_by('-fecha_publicacion')[:1]
    
    # Torneos para el filtro
    torneos = Torneo.objects.filter(activo=True)
    
    context = {
        'noticias': noticias,
        'noticias_destacadas': noticias_destacadas,
        'torneos': torneos,
    }
    return render(request, 'noticias/lista.html', context)


def detalle_noticia(request, pk):
    """Detalle de una noticia."""
    noticia = get_object_or_404(Noticia, pk=pk, activo=True)
    
    # Noticias relacionadas (mismo torneo o más recientes)
    noticias_relacionadas = Noticia.objects.filter(
        activo=True
    ).exclude(pk=pk).order_by('-fecha_publicacion')[:4]
    
    if noticia.torneo:
        noticias_relacionadas = Noticia.objects.filter(
            activo=True,
            torneo=noticia.torneo
        ).exclude(pk=pk).order_by('-fecha_publicacion')[:4]
    
    context = {
        'noticia': noticia,
        'noticias_relacionadas': noticias_relacionadas
    }
    return render(request, 'noticias/detalle.html', context)

