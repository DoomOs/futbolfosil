from django.test import TestCase
from .models import Publicidad


class PublicidadModelTestCase(TestCase):
    def setUp(self):
        self.publicidad = Publicidad.objects.create(
            nombre='Publicidad Test',
            tipo='patrocinador',
            activo=True,
            orden=1
        )
    
    def test_publicidad_creation(self):
        """Verifica la creación de una publicidad"""
        self.assertEqual(self.publicidad.nombre, 'Publicidad Test')
        self.assertTrue(self.publicidad.activo)
        self.assertEqual(self.publicidad.orden, 1)
    
    def test_publicidad_str_representation(self):
        """Verifica la representación string de la publicidad"""
        self.assertEqual(str(self.publicidad), 'Publicidad Test')
