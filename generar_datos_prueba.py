"""
Script para generar datos de prueba para la aplicación Fútbol Fósil.
Ejecutar con: python manage.py shell < generar_datos_prueba.py
O desde el shell de Django: exec(open('generar_datos_prueba.py').read())
"""

from datetime import date, datetime, timedelta
from django.contrib.auth.models import User
from equipos.models import Equipo, Jugador, TransferenciaJugador, AsignacionTorneo
from torneos.models import Torneo, Partido, Gol, Tarjeta
from noticias.models import Noticia
from publicidad.models import Publicidad, Publicacion

print("=" * 60)
print("GENERANDO DATOS DE PRUEBA PARA FÚTBOL FÓSIL")
print("=" * 60)

# 1. Crear superusuario si no existe
print("\n[1/8] Creando usuario administrador...")
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@futbolfosil.com', 'admin123')
    print("✓ Usuario 'admin' creado (password: admin123)")
else:
    print("✓ Usuario 'admin' ya existe")

# 2. Crear Equipos
print("\n[2/8] Creando equipos...")
equipos_data = [
    {"nombre": "Titanes FC", "descripcion": "Equipo legendario con amplia trayectoria"},
    {"nombre": "Águilas Doradas", "descripcion": "Campeones de la última temporada"},
    {"nombre": "Leones del Norte", "descripcion": "Equipo aguerrido del norte del país"},
    {"nombre": "Dragones Rojos", "descripcion": "Nuevo equipo con gran potencial"},
    {"nombre": "Halcones United", "descripcion": "Equipo juvenil en ascenso"},
    {"nombre": "Pumas FC", "descripcion": "Tradición y garra en cada partido"},
]

equipos = []
for data in equipos_data:
    equipo, created = Equipo.objects.get_or_create(
        nombre=data["nombre"],
        defaults={
            "descripcion": data["descripcion"],
            "fundacion": date(2015, 1, 1),
            "activo": True
        }
    )
    equipos.append(equipo)
    if created:
        print(f"✓ {equipo.nombre}")

# 3. Crear Jugadores y Transferencias
print("\n[3/8] Creando jugadores y asignándolos a equipos...")
posiciones = ['portero', 'defensa', 'medio', 'delantero']
jugadores_creados = 0

for equipo in equipos:
    for i in range(11):  # 11 jugadores por equipo
        posicion = posiciones[i % 4]
        jugador, created = Jugador.objects.get_or_create(
            nombre=f"{equipo.nombre.split()[0]} Player {i+1}",
            defaults={
                "fecha_nacimiento": date(1995 + (i % 10), (i % 12) + 1, 15),
                "posicion": posicion,
                "activo": True
            }
        )
        
        if created:
            # Crear transferencia actual
            TransferenciaJugador.objects.create(
                jugador=jugador,
                equipo=equipo,
                numero=i + 1,
                fecha_inicio=date(2024, 1, 1),
                activo=True
            )
            jugadores_creados += 1

print(f"✓ {jugadores_creados} jugadores creados y asignados")

# 4. Crear Torneos
print("\n[4/8] Creando torneos...")
torneos_data = [
    {
        "nombre": "Torneo Apertura 2025",
        "fecha_inicio": date(2025, 1, 15),
        "fecha_fin": date(2025, 6, 30),
        "activo": True,
        "mostrar_en_portada": True
    },
    {
        "nombre": "Copa de Campeones",
        "fecha_inicio": date(2025, 7, 1),
        "fecha_fin": date(2025, 12, 15),
        "activo": True,
        "mostrar_en_portada": True
    },
]

torneos = []
for data in torneos_data:
    torneo, created = Torneo.objects.get_or_create(
        nombre=data["nombre"],
        defaults=data
    )
    torneos.append(torneo)
    if created:
        print(f"✓ {torneo.nombre}")
        
        # Asignar equipos al torneo
        for equipo in equipos:
            AsignacionTorneo.objects.get_or_create(
                torneo=torneo,
                equipo=equipo,
                defaults={"estado": "ACTIVO"}
            )

# 5. Crear Partidos
print("\n[5/8] Creando partidos...")
partidos_creados = 0
if len(equipos) >= 4:
    for torneo in torneos:
        # Crear 6 partidos de ejemplo
        partidos_ejemplo = [
            (equipos[0], equipos[1], 3, 2, True),
            (equipos[2], equipos[3], 1, 1, True),
            (equipos[4], equipos[5], 2, 0, True),
            (equipos[1], equipos[2], 0, 0, False),  # Próximo partido
            (equipos[3], equipos[4], 0, 0, False),
            (equipos[5], equipos[0], 0, 0, False),
        ]
        
        fecha_base = torneo.fecha_inicio
        for i, (local_eq, visitante_eq, goles_l, goles_v, jugado) in enumerate(partidos_ejemplo):
            asig_local = AsignacionTorneo.objects.get(torneo=torneo, equipo=local_eq)
            asig_visitante = AsignacionTorneo.objects.get(torneo=torneo, equipo=visitante_eq)
            
            partido, created = Partido.objects.get_or_create(
                torneo=torneo,
                local=asig_local,
                visitante=asig_visitante,
                defaults={
                    "fecha": fecha_base + timedelta(days=i*7),
                    "jugado": jugado,
                    "goles_local": goles_l if jugado else 0,
                    "goles_visitante": goles_v if jugado else 0,
                    "activo": True
                }
            )
            if created:
                partidos_creados += 1

print(f"✓ {partidos_creados} partidos creados")

# 6. Crear Noticias
print("\n[6/8] Creando noticias...")
noticias_data = [
    {
        "titulo": "¡Inicia el Torneo Apertura 2025!",
        "contenido": "Con gran entusiasmo damos inicio al Torneo Apertura 2025. Los mejores equipos de la región se enfrentarán en una emocionante competencia que promete grandes partidos y momentos inolvidables.",
        "destacado": True,
        "torneo": torneos[0] if torneos else None
    },
    {
        "titulo": "Titanes FC lidera la tabla de posiciones",
        "contenido": "Después de una brillante actuación en las primeras jornadas, Titanes FC se coloca como líder absoluto del torneo con un rendimiento impecable.",
        "destacado": True,
        "torneo": torneos[0] if torneos else None
    },
    {
        "titulo": "Águilas Doradas ficha a nuevo delantero",
        "contenido": "El equipo campeón ha anunciado la incorporación de un talentoso delantero que reforzará su línea ofensiva para los próximos encuentros.",
        "destacado": False,
        "torneo": torneos[0] if torneos else None
    },
    {
        "titulo": "Gran partido: Leones del Norte vs Dragones Rojos",
        "contenido": "Un encuentro lleno de emociones donde ambos equipos demostraron su calidad y entrega en la cancha. El resultado final no hizo justicia al nivel mostrado.",
        "destacado": False,
        "torneo": torneos[0] if torneos else None
    },
]

for data in noticias_data:
    noticia, created = Noticia.objects.get_or_create(
        titulo=data["titulo"],
        defaults={
            "contenido": data["contenido"],
            "destacado": data["destacado"],
            "torneo": data["torneo"],
            "activo": True
        }
    )
    if created:
        print(f"✓ {noticia.titulo}")

# 7. Crear Publicidad (Patrocinadores)
print("\n[7/8] Creando publicidad de patrocinadores...")
publicidades_data = [
    {"nombre": "Deportes Extremos SA", "descripcion": "Tu tienda deportiva de confianza", "orden": 1},
    {"nombre": "Bebidas Refrescantes", "descripcion": "Hidratación para campeones", "orden": 2},
    {"nombre": "Banco del Deporte", "descripcion": "Financiamos tus sueños deportivos", "orden": 3},
]

for data in publicidades_data:
    pub, created = Publicidad.objects.get_or_create(
        nombre=data["nombre"],
        defaults={
            "descripcion": data["descripcion"],
            "activo": True,
            "tipo": "patrocinador",
            "orden": data["orden"]
        }
    )
    if created:
        print(f"✓ {pub.nombre}")

# 8. Crear Publicaciones
print("\n[8/8] Creando publicaciones institucionales...")
publicaciones_data = [
    {
        "titulo": "Nuevo formato de competencia aprobado",
        "contenido": "La junta directiva ha aprobado un nuevo formato de competencia que promete hacer los torneos aún más emocionantes. Los cambios entrarán en vigor la próxima temporada.",
        "destacado": True
    },
    {
        "titulo": "Inscripciones abiertas para nueva temporada",
        "contenido": "Ya están abiertas las inscripciones para equipos que deseen participar en la próxima temporada. No pierdas esta oportunidad de formar parte de la mejor liga amateur.",
        "destacado": False
    },
]

for data in publicaciones_data:
    pub, created = Publicacion.objects.get_or_create(
        titulo=data["titulo"],
        defaults={
            "contenido": data["contenido"],
            "destacado": data["destacado"],
            "activo": True
        }
    )
    if created:
        print(f"✓ {pub.titulo}")

print("\n" + "=" * 60)
print("✓ DATOS DE PRUEBA GENERADOS EXITOSAMENTE")
print("=" * 60)
print("\nCredenciales de acceso:")
print("Usuario: admin")
print("Contraseña: admin123")
print("\nPuedes acceder al panel administrativo en: http://127.0.0.1:8000/panel/")
print("=" * 60)
