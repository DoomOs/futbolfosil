from django.shortcuts import render
from .models import Publicidad


def lista_publicidades(request):
    """Lista de publicidades activas (para uso interno o público)."""
    publicidades = Publicidad.objects.filter(activo=True).order_by('orden')
    return render(request, 'publicidad/lista.html', {'publicidades': publicidades})
