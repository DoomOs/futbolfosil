from django.test import TestCase
from .models import Noticia
from torneos.models import Torneo
from datetime import date


class NoticiaModelTestCase(TestCase):
    def setUp(self):
        self.torneo = Torneo.objects.create(
            nombre='Torneo Test',
            descripcion='Test',
            tipo='liga',
            fecha_inicio=date(2025, 1, 1)
        )
        self.noticia = Noticia.objects.create(
            titulo='Noticia Test',
            contenido='Contenido de prueba',
            torneo=self.torneo,
            activo=True,
            destacado=True
        )
    
    def test_noticia_creation(self):
        """Verifica la creación de una noticia"""
        self.assertEqual(self.noticia.titulo, 'Noticia Test')
        self.assertTrue(self.noticia.activo)
        self.assertTrue(self.noticia.destacado)
    
    def test_noticia_str_representation(self):
        """Verifica la representación string de la noticia"""
        self.assertEqual(str(self.noticia), 'Noticia Test')
