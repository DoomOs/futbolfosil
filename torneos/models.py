from django.db import models


class Torneo(models.Model):
    """Representa un torneo de fútbol."""
    TIPO_CHOICES = [
        ('liga', 'Liga'),
        ('eliminacion', 'Eliminación'),
        ('grupos', 'Grupos'),
    ]
    
    nombre = models.CharField(max_length=120)
    descripcion = models.TextField()
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES, default='liga')
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField(null=True, blank=True)
    activo = models.BooleanField(default=True)
    mostrar_en_portada = models.BooleanField(default=False, help_text="Si está marcado, aparecerá en la landing page")
    reglas = models.JSONField(default=dict, help_text="JSON con reglas del torneo: puntos_victoria, puntos_empate, ida_vuelta, etc.")
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Torneo'
        verbose_name_plural = 'Torneos'
        ordering = ['-activo', '-fecha_inicio']
        indexes = [
            models.Index(fields=['activo', 'mostrar_en_portada']),
            models.Index(fields=['tipo']),
        ]

    def __str__(self):
        return self.nombre


class Partido(models.Model):
    """Representa un partido entre dos equipos en un torneo."""
    torneo = models.ForeignKey(Torneo, on_delete=models.CASCADE, related_name='partidos')
    local = models.ForeignKey('equipos.AsignacionTorneo', related_name='partidos_local', on_delete=models.CASCADE)
    visitante = models.ForeignKey('equipos.AsignacionTorneo', related_name='partidos_visitante', on_delete=models.CASCADE)
    fecha = models.DateTimeField()
    ronda = models.CharField(max_length=50, blank=True, help_text="Ej: Jornada 1, Semifinal, etc.")
    goles_local = models.PositiveIntegerField(default=0)
    goles_visitante = models.PositiveIntegerField(default=0)
    jugado = models.BooleanField(default=False)
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Partido'
        verbose_name_plural = 'Partidos'
        ordering = ['fecha']
        indexes = [
            models.Index(fields=['torneo', 'fecha']),
            models.Index(fields=['jugado']),
        ]

    def __str__(self):
        return f"{self.local.equipo.nombre} vs {self.visitante.equipo.nombre} - {self.torneo.nombre}"


class Gol(models.Model):
    """Representa un gol anotado en un partido."""
    partido = models.ForeignKey(Partido, on_delete=models.CASCADE, related_name='goles')
    jugador = models.ForeignKey('equipos.Jugador', on_delete=models.CASCADE, related_name='goles')
    equipo = models.ForeignKey('equipos.AsignacionTorneo', on_delete=models.CASCADE)
    minuto = models.PositiveIntegerField()

    class Meta:
        verbose_name = 'Gol'
        verbose_name_plural = 'Goles'
        ordering = ['minuto']
        indexes = [
            models.Index(fields=['partido']),
            models.Index(fields=['jugador']),
        ]

    def __str__(self):
        return f"Gol de {self.jugador.nombre} - min {self.minuto}"
    
    def clean(self):
        """Validaciones personalizadas."""
        from django.core.exceptions import ValidationError
        
        # Validar que el minuto sea positivo
        if self.minuto < 1:
            raise ValidationError({
                'minuto': 'El minuto debe ser mayor a 0.'
            })
        
        # Validar que el minuto no exceda 120 (incluyendo tiempos extra)
        if self.minuto > 120:
            raise ValidationError({
                'minuto': 'El minuto no puede ser mayor a 120 (incluye tiempo extra).'
            })
        
        # Validar que el jugador pertenezca a uno de los equipos del partido
        if self.partido and self.equipo:
            if self.equipo not in [self.partido.local, self.partido.visitante]:
                raise ValidationError({
                    'equipo': 'El equipo seleccionado no participa en este partido.'
                })
    
    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)


class Tarjeta(models.Model):
    """Representa una tarjeta mostrada a un jugador."""
    TIPO_CHOICES = [
        ('amarilla', 'Amarilla'),
        ('roja', 'Roja'),
    ]
    
    partido = models.ForeignKey(Partido, on_delete=models.CASCADE, related_name='tarjetas')
    jugador = models.ForeignKey('equipos.Jugador', on_delete=models.CASCADE, related_name='tarjetas')
    equipo = models.ForeignKey('equipos.AsignacionTorneo', on_delete=models.CASCADE, related_name='tarjetas', null=True, blank=True, help_text='Equipo del jugador al momento de la infracción')
    tipo = models.CharField(max_length=10, choices=TIPO_CHOICES)
    minuto = models.PositiveIntegerField()

    class Meta:
        verbose_name = 'Tarjeta'
        verbose_name_plural = 'Tarjetas'
        ordering = ['minuto']
        indexes = [
            models.Index(fields=['partido']),
            models.Index(fields=['jugador']),
            models.Index(fields=['tipo']),
            models.Index(fields=['equipo']),
        ]

    def __str__(self):
        return f"Tarjeta {self.tipo} a {self.jugador.nombre} - min {self.minuto}"
    
    def clean(self):
        """Validaciones personalizadas."""
        from django.core.exceptions import ValidationError
        
        # Validar que el minuto sea positivo
        if self.minuto < 1:
            raise ValidationError({
                'minuto': 'El minuto debe ser mayor a 0.'
            })
        
        # Validar que el minuto no exceda 120 (incluyendo tiempos extra)
        if self.minuto > 120:
            raise ValidationError({
                'minuto': 'El minuto no puede ser mayor a 120 (incluye tiempo extra).'
            })
        
        # Validar que el equipo pertenezca al partido
        if self.partido and self.equipo:
            if self.equipo not in [self.partido.local, self.partido.visitante]:
                raise ValidationError({
                    'equipo': 'El equipo seleccionado no participa en este partido.'
                })
        
        # Validar que el tipo sea válido
        if self.tipo not in ['amarilla', 'roja', 'AMARILLA', 'ROJA']:
            raise ValidationError({
                'tipo': 'El tipo de tarjeta debe ser "amarilla" o "roja".'
            })
    
    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)


class Lesion(models.Model):
    """Representa una lesión de un jugador."""
    jugador = models.ForeignKey('equipos.Jugador', on_delete=models.CASCADE, related_name='lesiones')
    partido = models.ForeignKey(Partido, on_delete=models.SET_NULL, blank=True, null=True, related_name='lesiones')
    descripcion = models.TextField()
    minuto = models.PositiveIntegerField(blank=True, null=True)
    fecha_lesion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Lesión'
        verbose_name_plural = 'Lesiones'
        ordering = ['-fecha_lesion']
        indexes = [
            models.Index(fields=['fecha_lesion']),
            models.Index(fields=['jugador']),
        ]

    def __str__(self):
        return f"Lesión de {self.jugador.nombre}"


class Parada(models.Model):
    """Representa una parada/atajada de un portero durante un partido."""
    partido = models.ForeignKey(Partido, on_delete=models.CASCADE, related_name='paradas')
    jugador = models.ForeignKey('equipos.Jugador', on_delete=models.CASCADE, related_name='paradas')
    minuto = models.PositiveIntegerField()
    tipo = models.CharField(
        max_length=20, 
        choices=[
            ('normal', 'Normal'),
            ('penal', 'Penal'),
            ('uno_a_uno', 'Uno a Uno'),
        ],
        default='normal',
        help_text='Tipo de parada realizada'
    )

    class Meta:
        verbose_name = 'Parada'
        verbose_name_plural = 'Paradas'
        ordering = ['minuto']
        indexes = [
            models.Index(fields=['partido']),
            models.Index(fields=['jugador']),
        ]

    def __str__(self):
        return f"Parada de {self.jugador.nombre} - min {self.minuto}"
