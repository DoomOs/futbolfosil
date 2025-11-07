from django.test import TestCase
from datetime import date
from .models import Torneo, Partido
from equipos.models import Equipo, AsignacionTorneo


class TorneoModelTestCase(TestCase):
    def setUp(self):
        self.torneo = Torneo.objects.create(
            nombre='Torneo Test',
            descripcion='Descripción de prueba',
            tipo='liga',
            fecha_inicio=date(2025, 1, 1),
            activo=True,
            mostrar_en_portada=True,
            reglas={'puntos_victoria': 3, 'puntos_empate': 1}
        )
    
    def test_torneo_creation(self):
        """Verifica que se crea correctamente un torneo"""
        self.assertEqual(self.torneo.nombre, 'Torneo Test')
        self.assertTrue(self.torneo.activo)
        self.assertEqual(self.torneo.reglas['puntos_victoria'], 3)
    
    def test_torneo_str_representation(self):
        """Verifica la representación string del torneo"""
        self.assertEqual(str(self.torneo), 'Torneo Test')


class PartidoModelTestCase(TestCase):
    def setUp(self):
        self.torneo = Torneo.objects.create(
            nombre='Torneo Test',
            descripcion='Test',
            tipo='liga',
            fecha_inicio=date(2025, 1, 1)
        )
        equipo1 = Equipo.objects.create(nombre='Equipo A')
        equipo2 = Equipo.objects.create(nombre='Equipo B')
        self.asig1 = AsignacionTorneo.objects.create(torneo=self.torneo, equipo=equipo1)
        self.asig2 = AsignacionTorneo.objects.create(torneo=self.torneo, equipo=equipo2)
    
    def test_partido_creation(self):
        """Verifica la creación de un partido"""
        from datetime import datetime
        partido = Partido.objects.create(
            torneo=self.torneo,
            local=self.asig1,
            visitante=self.asig2,
            fecha=datetime(2025, 1, 15, 18, 0),
            ronda='Jornada 1'
        )
        self.assertEqual(partido.torneo, self.torneo)
        self.assertFalse(partido.jugado)
        self.assertEqual(partido.goles_local, 0)
