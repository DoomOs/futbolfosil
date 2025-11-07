"""
Script para poblar la base de datos con datos de ejemplo.
Ejecutar: python manage.py shell < scripts/seed_data.py
O bien crear un management command.
"""

from django.contrib.auth.models import User
from torneos.models import Torneo, Partido, Gol, Tarjeta
from equipos.models import Equipo, AsignacionTorneo, Jugador
from noticias.models import Noticia
from publicidad.models import Publicidad
from datetime import date, datetime, timedelta

# Limpiar datos existentes (opcional, comentar si no quieres borrar)
# Partido.objects.all().delete()
# AsignacionTorneo.objects.all().delete()
# Jugador.objects.all().delete()
# Equipo.objects.all().delete()
# Torneo.objects.all().delete()
# Noticia.objects.all().delete()
# Publicidad.objects.all().delete()

print("Creando torneos...")
torneo1 = Torneo.objects.create(
    nombre='Liga Primavera 2025',
    descripcion='Torneo de primavera con los mejores equipos locales',
    tipo='liga',
    fecha_inicio=date(2025, 3, 1),
    fecha_fin=date(2025, 6, 30),
    activo=True,
    mostrar_en_portada=True,
    reglas={'puntos_victoria': 3, 'puntos_empate': 1, 'ida_vuelta': True}
)

torneo2 = Torneo.objects.create(
    nombre='Copa Verano 2025',
    descripcion='Copa de eliminación directa',
    tipo='eliminacion',
    fecha_inicio=date(2025, 7, 1),
    fecha_fin=date(2025, 8, 31),
    activo=True,
    mostrar_en_portada=True,
    reglas={'puntos_victoria': 3, 'tiempo_extra': True}
)

print("Creando equipos...")
equipos_data = [
    {'nombre': 'Tigres FC', 'fundacion': date(2010, 1, 15)},
    {'nombre': 'Águilas United', 'fundacion': date(2012, 3, 20)},
    {'nombre': 'Leones del Sur', 'fundacion': date(2008, 5, 10)},
    {'nombre': 'Halcones FC', 'fundacion': date(2015, 7, 25)},
    {'nombre': 'Dragones Rojos', 'fundacion': date(2011, 9, 30)},
    {'nombre': 'Panteras Negras', 'fundacion': date(2013, 11, 5)},
]

equipos = []
for data in equipos_data:
    equipo = Equipo.objects.create(
        nombre=data['nombre'],
        fundacion=data['fundacion'],
        descripcion=f'Club deportivo {data["nombre"]}',
        activo=True
    )
    equipos.append(equipo)
    print(f"  - {equipo.nombre}")

print("Asignando equipos al torneo...")
asignaciones = []
for equipo in equipos:
    asig = AsignacionTorneo.objects.create(
        torneo=torneo1,
        equipo=equipo,
        estado='ACTIVO'
    )
    asignaciones.append(asig)

print("Creando jugadores...")
posiciones = ['portero', 'defensa', 'medio', 'delantero']
nombres = [
    'Juan Pérez', 'Carlos García', 'Luis Martínez', 'Miguel Rodríguez',
    'Pedro Sánchez', 'Jorge López', 'Roberto Fernández', 'Diego Torres',
    'Fernando Ruiz', 'Alberto Morales', 'Andrés Jiménez'
]

for equipo in equipos[:3]:  # Solo primeros 3 equipos para ejemplo
    for i, nombre in enumerate(nombres[:11], start=1):
        posicion = posiciones[min(i // 3, 3)]  # Distribuir posiciones
        Jugador.objects.create(
            nombre=nombre,
            numero=i,
            posicion=posicion,
            equipo=equipo,
            activo=True
        )
    print(f"  - Jugadores creados para {equipo.nombre}")

print("Creando partidos...")
fecha_base = datetime(2025, 3, 15, 18, 0)
for i in range(3):
    partido = Partido.objects.create(
        torneo=torneo1,
        local=asignaciones[i * 2],
        visitante=asignaciones[i * 2 + 1],
        fecha=fecha_base + timedelta(days=i * 7),
        ronda=f'Jornada {i + 1}',
        goles_local=0,
        goles_visitante=0,
        jugado=False,
        activo=True
    )
    print(f"  - {partido}")

print("Creando noticias...")
noticias_data = [
    {
        'titulo': 'Inicio de la Liga Primavera 2025',
        'contenido': 'Este sábado inicia la emocionante Liga Primavera 2025 con 6 equipos participantes. El torneo promete grandes emociones y partidos de alto nivel.',
        'destacado': True
    },
    {
        'titulo': 'Tigres FC refuerza su plantilla',
        'contenido': 'El equipo ha anunciado la incorporación de tres nuevos jugadores para esta temporada. Las expectativas son altas.',
        'destacado': True
    },
    {
        'titulo': 'Calendario completo del torneo',
        'contenido': 'Ya está disponible el calendario completo de la Liga Primavera. Los partidos se jugarán todos los sábados a las 18:00 horas.',
        'destacado': False
    }
]

for data in noticias_data:
    noticia = Noticia.objects.create(
        torneo=torneo1,
        titulo=data['titulo'],
        contenido=data['contenido'],
        activo=True,
        destacado=data['destacado']
    )
    print(f"  - {noticia.titulo}")

print("Creando publicidades...")
publicidades_data = [
    {'nombre': 'Deportes García', 'tipo': 'patrocinador', 'orden': 1},
    {'nombre': 'Restaurante El Gol', 'tipo': 'patrocinador', 'orden': 2},
    {'nombre': 'Tienda Deportiva Pro', 'tipo': 'patrocinador', 'orden': 3},
]

for data in publicidades_data:
    pub = Publicidad.objects.create(
        nombre=data['nombre'],
        tipo=data['tipo'],
        url='https://ejemplo.com',
        activo=True,
        orden=data['orden']
    )
    print(f"  - {pub.nombre}")

print("\n✅ Datos de ejemplo creados exitosamente!")
print("\nResumen:")
print(f"  - Torneos: {Torneo.objects.count()}")
print(f"  - Equipos: {Equipo.objects.count()}")
print(f"  - Jugadores: {Jugador.objects.count()}")
print(f"  - Partidos: {Partido.objects.count()}")
print(f"  - Noticias: {Noticia.objects.count()}")
print(f"  - Publicidades: {Publicidad.objects.count()}")
