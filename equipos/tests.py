from django.test import TestCase
from .models import Equipo, Jugador, AsignacionTorneo
from torneos.models import Torneo
from datetime import date


class EquipoModelTestCase(TestCase):
    def setUp(self):
        self.equipo = Equipo.objects.create(
            nombre='Equipo Test',
            descripcion='Equipo de prueba',
            fundacion=date(2020, 1, 1),
            activo=True
        )
    
    def test_equipo_creation(self):
        """Verifica que se crea correctamente un equipo"""
        self.assertEqual(self.equipo.nombre, 'Equipo Test')
        self.assertTrue(self.equipo.activo)
    
    def test_equipo_str_representation(self):
        """Verifica la representación string del equipo"""
        self.assertEqual(str(self.equipo), 'Equipo Test')


class JugadorModelTestCase(TestCase):
    def setUp(self):
        self.equipo = Equipo.objects.create(nombre='Equipo Test')
        self.jugador = Jugador.objects.create(
            nombre='Jugador Test',
            numero=10,
            posicion='delantero',
            equipo=self.equipo,
            activo=True
        )
    
    def test_jugador_creation(self):
        """Verifica la creación de un jugador"""
        self.assertEqual(self.jugador.nombre, 'Jugador Test')
        self.assertEqual(self.jugador.numero, 10)
        self.assertEqual(self.jugador.equipo, self.equipo)
    
    def test_jugador_unique_number_per_team(self):
        """Verifica que el número es único por equipo"""
        with self.assertRaises(Exception):
            Jugador.objects.create(
                nombre='Otro Jugador',
                numero=10,  # Mismo número
                posicion='medio',
                equipo=self.equipo
            )


class AsignacionTorneoTestCase(TestCase):
    def setUp(self):
        self.torneo = Torneo.objects.create(
            nombre='Torneo Test',
            descripcion='Test',
            tipo='liga',
            fecha_inicio=date(2025, 1, 1)
        )
        self.equipo = Equipo.objects.create(nombre='Equipo Test')
    
    def test_asignacion_creation(self):
        """Verifica la creación de una asignación"""
        asig = AsignacionTorneo.objects.create(
            torneo=self.torneo,
            equipo=self.equipo,
            estado='ACTIVO'
        )
        self.assertEqual(asig.estado, 'ACTIVO')
        self.assertEqual(asig.torneo, self.torneo)
