from django.db import models
import uuid
import os


def publicidad_imagen_path(instance, filename):
    """Genera path único para imágenes de publicidad."""
    ext = filename.split('.')[-1]
    filename = f"{uuid.uuid4().hex}.{ext}"
    return os.path.join('publicidad', filename)


def publicacion_imagen_path(instance, filename):
    """Genera path único para imágenes de publicaciones."""
    ext = filename.split('.')[-1]
    filename = f"{uuid.uuid4().hex}.{ext}"
    return os.path.join('publicaciones', filename)


class Publicidad(models.Model):
    """Representa un anuncio o banner publicitario de patrocinadores."""
    TIPO_CHOICES = [
        ('torneo', 'Torneo'),
        ('patrocinador', 'Patrocinador'),
    ]
    
    nombre = models.CharField(max_length=120)
    descripcion = models.TextField(blank=True, null=True, help_text="Descripción del patrocinador")
    imagen = models.ImageField(upload_to=publicidad_imagen_path)
    link = models.URLField(blank=True, null=True, help_text="URL del sitio web del patrocinador")
    activo = models.BooleanField(default=True)
    tipo = models.CharField(max_length=15, choices=TIPO_CHOICES, default='patrocinador')
    orden = models.PositiveIntegerField(default=0, help_text="Orden de aparición (menor primero)")

    class Meta:
        verbose_name = 'Publicidad'
        verbose_name_plural = 'Publicidades'
        ordering = ['orden', 'nombre']
        indexes = [
            models.Index(fields=['activo', 'tipo']),
            models.Index(fields=['orden']),
        ]

    def __str__(self):
        return self.nombre


class Publicacion(models.Model):
    """
    Modelo para publicaciones propias del sitio (comunicados, anuncios institucionales).
    Diferente de Publicidad que son patrocinadores externos.
    """
    titulo = models.CharField(max_length=200)
    contenido = models.TextField()
    imagen = models.ImageField(upload_to=publicacion_imagen_path, blank=True, null=True)
    fecha_publicacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    activo = models.BooleanField(default=True)
    destacado = models.BooleanField(default=False, help_text="Si aparecerá en el carrusel de la portada")
    
    class Meta:
        verbose_name = 'Publicación'
        verbose_name_plural = 'Publicaciones'
        ordering = ['-fecha_publicacion']
        indexes = [
            models.Index(fields=['activo', 'destacado']),
            models.Index(fields=['fecha_publicacion']),
        ]
    
    def __str__(self):
        return self.titulo
