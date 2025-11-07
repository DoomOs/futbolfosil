# Futbol Fosil - Sistema de Gestión de Torneos de Fútbol

Proyecto Django completo para gestionar torneos de fútbol con diferentes formatos, equipos, jugadores, partidos, noticias y publicidad.

## Características

- **Django 5+** con Function-Based Views
- **HTMX** para interactividad sin recargar página
- **Bootstrap 5** para diseño responsivo
- **SweetAlert2** para mensajes elegantes
- Arquitectura modular con apps separadas (core, torneos, equipos, noticias, publicidad)
- Panel administrativo personalizado
- Middleware de seguridad para admin
- Soporte para múltiples torneos simultáneos
- Sistema de asignación de equipos con estados (activo, eliminado, retirado, sancionado)

## Requisitos

- Python 3.12+
- pip
- virtualenv (recomendado)

## Instalación

### 1. Clonar el repositorio

```powershell
git clone https://github.com/DoomOs/futbolfosil.git
cd futbolfosil
```

### 2. Crear y activar entorno virtual

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Instalar dependencias

```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Aplicar migraciones

```powershell
python manage.py makemigrations
python manage.py migrate
```

### 5. Crear superusuario

```powershell
python manage.py createsuperuser
```

### 6. Ejecutar servidor

```powershell
python manage.py runserver
```

## Rutas principales

- `/` - Landing page (portada con torneos, noticias, estadísticas)
- `/login/` - Iniciar sesión
- `/panel/` - Panel administrativo privado (requiere autenticación)
- `/torneos/` - Lista de torneos
- `/torneos/<id>/` - Detalle de torneo
- `/equipos/` - Lista de equipos
- `/equipos/<id>/` - Detalle de equipo con plantilla
- `/noticias/` - Lista de noticias
- `/noticias/<id>/` - Detalle de noticia
- `/admin/` - Admin de Django (solo usuarios staff)

## Estructura del proyecto

```
futbolfosil/
├── core/                  # Landing, autenticación, panel
├── torneos/               # Gestión de torneos y partidos
├── equipos/               # Equipos, jugadores y asignaciones
├── noticias/              # Noticias y novedades
├── publicidad/            # Anuncios y patrocinadores
├── templates/             # Templates globales
├── static/                # Archivos estáticos globales
├── media/                 # Archivos subidos (imágenes)
├── futbolfosil/           # Configuración del proyecto
├── manage.py
├── requirements.txt
└── README.md
```

## Modelos principales

### Torneo
- Nombre, descripción, tipo (liga, eliminación, grupos)
- Fechas de inicio y fin
- Activo / Mostrar en portada
- Reglas en JSON (puntos victoria, empate, ida/vuelta)

### Equipo
- Nombre, escudo, descripción, fundación
- Estado activo/inactivo

### AsignacionTorneo
- Relaciona equipos con torneos
- Estados: ACTIVO, ELIMINADO, RETIRADO, SANCIONADO
- Manejo de retiros sin afectar integridad

### Jugador
- Nombre, número, posición, foto
- Pertenece a un equipo

### Partido
- Torneo, local, visitante, fecha, ronda
- Goles y estado (jugado/pendiente)

### Gol, Tarjeta, Lesion
- Eventos de partidos con jugadores

### Noticia
- Título, contenido, imagen
- Destacado para portada

### Publicidad
- Nombre, imagen, URL, tipo, orden

## Características avanzadas

- **Middleware**: Bloquea `/admin/` a usuarios no staff
- **HTMX**: Selector de torneos dinámico en landing
- **Optimización**: `select_related` y `prefetch_related` en queries
- **Bootstrap 5**: Diseño moderno y responsivo
- **SweetAlert2**: Mensajes de éxito/error elegantes

## Próximas funcionalidades

- Generación automática de fixtures
- Cálculo automático de tabla de posiciones
- CRUD completo en panel privado
- Registro de resultados con HTMX
- Estadísticas avanzadas
- Exportación de datos

## Tecnologías

- Django 5.0
- Python 3.12
- Bootstrap 5.3.2
- HTMX 1.9.10
- SweetAlert2 11
- Pillow (manejo de imágenes)
- PostgreSQL / SQLite

## Licencia

Proyecto educativo - Todos los derechos reservados

## Autor

DoomOs - [GitHub](https://github.com/DoomOs)
 
