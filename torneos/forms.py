from django import forms
from .models import Torneo, Partido, Gol, Tarjeta, Lesion


class TorneoForm(forms.ModelForm):
    # Campos simplificados para reglas (en lugar de JSON)
    puntos_victoria = forms.IntegerField(
        initial=3,
        min_value=0,
        max_value=10,
        label="Puntos por Victoria",
        help_text="Puntos que se otorgan por ganar un partido",
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )
    puntos_empate = forms.IntegerField(
        initial=1,
        min_value=0,
        max_value=10,
        label="Puntos por Empate",
        help_text="Puntos que se otorgan por empatar un partido",
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )
    puntos_derrota = forms.IntegerField(
        initial=0,
        min_value=0,
        max_value=5,
        label="Puntos por Derrota",
        help_text="Puntos que se otorgan por perder (usualmente 0)",
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )
    ida_y_vuelta = forms.BooleanField(
        required=False,
        initial=False,
        label="Partidos de Ida y Vuelta",
        help_text="Cada equipo juega dos veces contra cada rival (local y visitante)",
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    desempate_goles = forms.BooleanField(
        required=False,
        initial=True,
        label="Desempate por Diferencia de Goles",
        help_text="En caso de empate en puntos, se usa la diferencia de goles",
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    desempate_directo = forms.BooleanField(
        required=False,
        initial=False,
        label="Desempate por Enfrentamiento Directo",
        help_text="En caso de empate, se considera el resultado entre equipos empatados",
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    
    class Meta:
        model = Torneo
        fields = ['nombre', 'descripcion', 'tipo', 'fecha_inicio', 'fecha_fin', 
                  'activo', 'mostrar_en_portada']
        widgets = {
            'fecha_inicio': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}, format='%Y-%m-%d'),
            'fecha_fin': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}, format='%Y-%m-%d'),
            'descripcion': forms.Textarea(attrs={'rows': 4, 'class': 'form-control'}),
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'tipo': forms.Select(attrs={'class': 'form-select'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Si estamos editando, cargar reglas existentes
        if self.instance.pk and self.instance.reglas:
            reglas = self.instance.reglas
            self.fields['puntos_victoria'].initial = reglas.get('puntos_victoria', 3)
            self.fields['puntos_empate'].initial = reglas.get('puntos_empate', 1)
            self.fields['puntos_derrota'].initial = reglas.get('puntos_derrota', 0)
            self.fields['ida_y_vuelta'].initial = reglas.get('ida_vuelta', False)
            self.fields['desempate_goles'].initial = reglas.get('desempate_goles', True)
            self.fields['desempate_directo'].initial = reglas.get('desempate_directo', False)
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        # Construir JSON de reglas desde los campos del formulario
        instance.reglas = {
            'puntos_victoria': self.cleaned_data['puntos_victoria'],
            'puntos_empate': self.cleaned_data['puntos_empate'],
            'puntos_derrota': self.cleaned_data['puntos_derrota'],
            'ida_vuelta': self.cleaned_data['ida_y_vuelta'],
            'desempate_goles': self.cleaned_data['desempate_goles'],
            'desempate_directo': self.cleaned_data['desempate_directo'],
        }
        if commit:
            instance.save()
        return instance
    
    def clean(self):
        cleaned_data = super().clean()
        # Validar que victoria > empate > derrota
        pv = cleaned_data.get('puntos_victoria', 0)
        pe = cleaned_data.get('puntos_empate', 0)
        pd = cleaned_data.get('puntos_derrota', 0)
        
        if pv < pe:
            raise forms.ValidationError(
                "Los puntos por victoria deben ser mayores o iguales a los puntos por empate."
            )
        if pe < pd:
            raise forms.ValidationError(
                "Los puntos por empate deben ser mayores o iguales a los puntos por derrota."
            )
        
        return cleaned_data


class PartidoForm(forms.ModelForm):
    class Meta:
        model = Partido
        fields = ['torneo', 'local', 'visitante', 'fecha', 'ronda', 'goles_local', 'goles_visitante', 'jugado', 'activo']
        widgets = {
            'fecha': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
            'torneo': forms.Select(attrs={'class': 'form-select'}),
            'local': forms.Select(attrs={'class': 'form-select'}),
            'visitante': forms.Select(attrs={'class': 'form-select'}),
            'ronda': forms.TextInput(attrs={'class': 'form-control'}),
            'goles_local': forms.NumberInput(attrs={'class': 'form-control'}),
            'goles_visitante': forms.NumberInput(attrs={'class': 'form-control'}),
        }


class GolForm(forms.ModelForm):
    class Meta:
        model = Gol
        fields = ['partido', 'jugador', 'equipo', 'minuto']
        widgets = {
            'partido': forms.Select(attrs={'class': 'form-select'}),
            'jugador': forms.Select(attrs={'class': 'form-select'}),
            'equipo': forms.Select(attrs={'class': 'form-select'}),
            'minuto': forms.NumberInput(attrs={'class': 'form-control'}),
        }


class TarjetaForm(forms.ModelForm):
    class Meta:
        model = Tarjeta
        fields = ['partido', 'jugador', 'equipo', 'tipo', 'minuto']
        widgets = {
            'partido': forms.Select(attrs={'class': 'form-select'}),
            'jugador': forms.Select(attrs={'class': 'form-select'}),
            'equipo': forms.Select(attrs={'class': 'form-select'}),
            'tipo': forms.Select(attrs={'class': 'form-select'}),
            'minuto': forms.NumberInput(attrs={'class': 'form-control'}),
        }


class LesionForm(forms.ModelForm):
    class Meta:
        model = Lesion
        fields = ['jugador', 'partido', 'descripcion', 'minuto']
        widgets = {
            'jugador': forms.Select(attrs={'class': 'form-select'}),
            'partido': forms.Select(attrs={'class': 'form-select'}),
            'descripcion': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'minuto': forms.NumberInput(attrs={'class': 'form-control'}),
        }
