from django import forms
from .models import Equipo, AsignacionTorneo, Jugador, TransferenciaJugador


class EquipoForm(forms.ModelForm):
    class Meta:
        model = Equipo
        fields = ['nombre', 'escudo', 'descripcion', 'fundacion', 'activo']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'descripcion': forms.Textarea(attrs={'rows': 4, 'class': 'form-control'}),
            'fundacion': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}, format='%Y-%m-%d'),
            'escudo': forms.FileInput(attrs={'class': 'form-control'}),
        }


class AsignacionTorneoForm(forms.ModelForm):
    class Meta:
        model = AsignacionTorneo
        fields = ['torneo', 'equipo', 'estado', 'observacion', 'fecha_retiro']
        widgets = {
            'torneo': forms.Select(attrs={'class': 'form-select'}),
            'equipo': forms.Select(attrs={'class': 'form-select'}),
            'estado': forms.Select(attrs={'class': 'form-select'}),
            'observacion': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'fecha_retiro': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}, format='%Y-%m-%d'),
        }


class JugadorForm(forms.ModelForm):
    """Formulario para crear/editar datos básicos del jugador."""
    class Meta:
        model = Jugador
        fields = ['nombre', 'fecha_nacimiento', 'posicion', 'activo', 'foto']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'fecha_nacimiento': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}, format='%Y-%m-%d'),
            'posicion': forms.Select(attrs={'class': 'form-select'}),
            'foto': forms.FileInput(attrs={'class': 'form-control'}),
        }


class TransferenciaJugadorForm(forms.ModelForm):
    """Formulario para crear/editar transferencias de jugadores a equipos."""
    class Meta:
        model = TransferenciaJugador
        fields = ['jugador', 'equipo', 'numero', 'fecha_inicio', 'fecha_fin', 'activo', 'observaciones']
        widgets = {
            'jugador': forms.Select(attrs={'class': 'form-select'}),
            'equipo': forms.Select(attrs={'class': 'form-select'}),
            'numero': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 99}),
            'fecha_inicio': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}, format='%Y-%m-%d'),
            'fecha_fin': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}, format='%Y-%m-%d'),
            'observaciones': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
        }
        labels = {
            'numero': 'Número de Camiseta',
            'fecha_inicio': 'Fecha de Inicio',
            'fecha_fin': 'Fecha de Fin (opcional)',
            'observaciones': 'Observaciones',
        }
