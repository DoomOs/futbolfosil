from django.db import models
import uuid
import os


def noticia_imagen_path(instance, filename):
    """Genera path único para imágenes de noticias."""
    ext = filename.split('.')[-1]
    filename = f"{uuid.uuid4().hex}.{ext}"
    return os.path.join('noticias', filename)


class Noticia(models.Model):
    """Representa una noticia o novedad relacionada con torneos."""
    torneo = models.ForeignKey('torneos.Torneo', on_delete=models.CASCADE, blank=True, null=True, related_name='noticias')
    titulo = models.CharField(max_length=150)
    contenido = models.TextField()
    imagen = models.ImageField(upload_to=noticia_imagen_path, blank=True, null=True)
    fecha_publicacion = models.DateTimeField(auto_now_add=True)
    activo = models.BooleanField(default=True)
    destacado = models.BooleanField(default=False, help_text="Si está marcado, aparecerá en la portada")

    class Meta:
        verbose_name = 'Noticia'
        verbose_name_plural = 'Noticias'
        ordering = ['-fecha_publicacion']
        indexes = [
            models.Index(fields=['activo', 'destacado']),
            models.Index(fields=['fecha_publicacion']),
        ]

    def __str__(self):
        return self.titulo
