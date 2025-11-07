from django.db import models
import uuid
import os


def equipo_escudo_path(instance, filename):
    """Genera path único para escudos de equipos."""
    ext = filename.split('.')[-1]
    filename = f"{uuid.uuid4().hex}.{ext}"
    return os.path.join('escudos', filename)


def jugador_foto_path(instance, filename):
    """Genera path único para fotos de jugadores."""
    ext = filename.split('.')[-1]
    filename = f"{uuid.uuid4().hex}.{ext}"
    return os.path.join('jugadores', filename)


class Equipo(models.Model):
    """Representa un equipo de fútbol."""
    nombre = models.CharField(max_length=120, unique=True)
    escudo = models.ImageField(upload_to=equipo_escudo_path, blank=True, null=True)
    descripcion = models.TextField(blank=True, null=True)
    fundacion = models.DateField(blank=True, null=True)
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Equipo'
        verbose_name_plural = 'Equipos'
        ordering = ['nombre']
        indexes = [
            models.Index(fields=['activo']),
            models.Index(fields=['nombre']),
        ]

    def __str__(self):
        return self.nombre


class AsignacionTorneo(models.Model):
    """
    Relaciona un equipo con un torneo específico.
    Permite manejar estados como retirado o sancionado sin afectar la integridad.
    """
    ESTADO_CHOICES = [
        ('ACTIVO', 'Activo'),
        ('ELIMINADO', 'Eliminado'),
        ('RETIRADO', 'Retirado'),
        ('SANCIONADO', 'Sancionado'),
    ]
    
    torneo = models.ForeignKey('torneos.Torneo', on_delete=models.CASCADE, related_name='asignaciones')
    equipo = models.ForeignKey(Equipo, on_delete=models.CASCADE, related_name='asignaciones')
    estado = models.CharField(max_length=15, choices=ESTADO_CHOICES, default='ACTIVO')
    observacion = models.TextField(blank=True, null=True, help_text="Notas sobre retiro, sanción, etc.")
    fecha_asignacion = models.DateField(auto_now_add=True)
    fecha_retiro = models.DateField(blank=True, null=True)

    class Meta:
        verbose_name = 'Asignación de Torneo'
        verbose_name_plural = 'Asignaciones de Torneo'
        unique_together = ('torneo', 'equipo')
        ordering = ['torneo', 'equipo']
        indexes = [
            models.Index(fields=['torneo', 'estado']),
            models.Index(fields=['equipo']),
        ]

    def __str__(self):
        return f"{self.equipo.nombre} en {self.torneo.nombre} ({self.estado})"


class Jugador(models.Model):
    """
    Representa un jugador de fútbol.
    El jugador es independiente del equipo para permitir transferencias y mantener historial.
    """
    POSICION_CHOICES = [
        ('portero', 'Portero'),
        ('defensa', 'Defensa'),
        ('medio', 'Medio'),
        ('delantero', 'Delantero'),
    ]
    
    nombre = models.CharField(max_length=120)
    fecha_nacimiento = models.DateField(blank=True, null=True, help_text="Fecha de nacimiento del jugador")
    posicion = models.CharField(max_length=15, choices=POSICION_CHOICES)
    activo = models.BooleanField(default=True, help_text="Si el jugador está activo en el sistema")
    foto = models.ImageField(upload_to=jugador_foto_path, blank=True, null=True)
    
    class Meta:
        verbose_name = 'Jugador'
        verbose_name_plural = 'Jugadores'
        ordering = ['nombre']
        indexes = [
            models.Index(fields=['activo']),
            models.Index(fields=['posicion']),
            models.Index(fields=['nombre']),
        ]

    def __str__(self):
        equipo_actual = self.equipo_actual()
        if equipo_actual:
            return f"{self.nombre} ({equipo_actual.nombre})"
        return f"{self.nombre} (Sin equipo)"
    
    def equipo_actual(self):
        """Retorna el equipo actual del jugador basado en la transferencia más reciente activa."""
        transferencia = self.transferencias.filter(activo=True, fecha_fin__isnull=True).order_by('-fecha_inicio').first()
        return transferencia.equipo if transferencia else None
    
    def numero_actual(self):
        """Retorna el número de camiseta actual del jugador."""
        transferencia = self.transferencias.filter(activo=True, fecha_fin__isnull=True).order_by('-fecha_inicio').first()
        return transferencia.numero if transferencia else None
    
    def historial_equipos(self):
        """Retorna el historial completo de equipos del jugador."""
        return self.transferencias.all().order_by('-fecha_inicio')


class TransferenciaJugador(models.Model):
    """
    Representa la vinculación de un jugador a un equipo en un período específico.
    Permite mantener historial completo de transferencias.
    """
    jugador = models.ForeignKey(Jugador, on_delete=models.CASCADE, related_name='transferencias')
    equipo = models.ForeignKey(Equipo, on_delete=models.CASCADE, related_name='transferencias_jugadores')
    numero = models.PositiveIntegerField(help_text="Número de camiseta en este equipo")
    fecha_inicio = models.DateField(help_text="Fecha de inicio en el equipo")
    fecha_fin = models.DateField(blank=True, null=True, help_text="Fecha de fin. Vacío si es la transferencia actual")
    activo = models.BooleanField(default=True, help_text="Si esta transferencia está activa")
    observaciones = models.TextField(blank=True, null=True, help_text="Notas sobre la transferencia")
    
    class Meta:
        verbose_name = 'Transferencia de Jugador'
        verbose_name_plural = 'Transferencias de Jugadores'
        ordering = ['-fecha_inicio']
        indexes = [
            models.Index(fields=['jugador', 'activo']),
            models.Index(fields=['equipo', 'activo']),
            models.Index(fields=['fecha_inicio']),
        ]
    
    def __str__(self):
        estado = "Activo" if self.activo and not self.fecha_fin else "Finalizado"
        return f"{self.jugador.nombre} → {self.equipo.nombre} ({estado})"
    
    def clean(self):
        """Validaciones personalizadas."""
        from django.core.exceptions import ValidationError
        
        # Validar que no existan múltiples transferencias activas para el mismo jugador
        if self.activo and not self.fecha_fin:
            transferencias_activas = TransferenciaJugador.objects.filter(
                jugador=self.jugador,
                activo=True,
                fecha_fin__isnull=True
            ).exclude(pk=self.pk)
            
            if transferencias_activas.exists():
                raise ValidationError({
                    'jugador': f'El jugador {self.jugador.nombre} ya tiene una transferencia activa en {transferencias_activas.first().equipo.nombre}. '
                               f'Debes finalizar la transferencia anterior antes de crear una nueva.'
                })
        
        # Validar que fecha_fin sea posterior a fecha_inicio
        if self.fecha_fin and self.fecha_inicio:
            if self.fecha_fin < self.fecha_inicio:
                raise ValidationError({
                    'fecha_fin': 'La fecha de fin debe ser posterior a la fecha de inicio.'
                })
        
        # Validar número de camiseta (1-99)
        if self.numero < 1 or self.numero > 99:
            raise ValidationError({
                'numero': 'El número de camiseta debe estar entre 1 y 99.'
            })
    
    def save(self, *args, **kwargs):
        # Ejecutar validaciones antes de guardar
        self.full_clean()
        
        # Si es una transferencia nueva y activa, desactivar transferencias anteriores del mismo jugador
        if self.activo and not self.fecha_fin:
            TransferenciaJugador.objects.filter(
                jugador=self.jugador, 
                activo=True, 
                fecha_fin__isnull=True
            ).exclude(pk=self.pk).update(activo=False, fecha_fin=self.fecha_inicio)
        super().save(*args, **kwargs)
