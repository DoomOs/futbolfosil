# 🏆 Fútbol Fósil - Sistema de Gestión de Torneos

Sistema completo para gestión de torneos de fútbol amateur con funcionalidades modernas y diseño profesional.

## ✨ Características Principales

### 🎯 Para Usuarios Públicos
- **Landing Page Moderna**: Hero section, estadísticas en vivo, carrusel de noticias
- **Página de Noticias**: Búsqueda, filtros por torneo, diseño en grid
- **Equipos y Torneos**: Visualización de equipos, jugadores y calendarios
- **Responsive**: Diseño adaptable a todos los dispositivos

### 🔐 Panel Administrativo
- **Gestión de Torneos**: CRUD completo con fixture automático
- **Equipos y Jugadores**: Sistema de transferencias con historial
- **Registro de Resultados**: Goles, tarjetas y estadísticas
- **Noticias y Publicidad**: Gestión de contenido
- **Publicaciones**: Comunicados institucionales

## 🚀 Instalación y Configuración

### 1. Clonar el repositorio
```bash
git clone <tu-repo>
cd futbolfosil
```

### 2. Crear entorno virtual
```bash
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac
```

### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 4. Configurar base de datos
El archivo `.env` ya está configurado para SQLite. Para usar MySQL:
```env
DB_ENGINE=mysql
DB_NAME=futbolfosil
DB_USER=tu_usuario
DB_PASSWORD=tu_password
DB_HOST=localhost
DB_PORT=3306
```

### 5. Aplicar migraciones
```bash
python manage.py migrate
```

### 6. Generar datos de prueba
```bash
Get-Content generar_datos_prueba.py | python manage.py shell
```

Esto creará:
- ✅ 6 equipos con 11 jugadores cada uno
- ✅ 2 torneos activos
- ✅ 12 partidos de ejemplo
- ✅ 4 noticias destacadas
- ✅ 3 patrocinadores
- ✅ 2 publicaciones institucionales
- ✅ Usuario admin (user: `admin`, pass: `admin123`)

### 7. Ejecutar el servidor
```bash
python manage.py runserver
```

Accede a: http://127.0.0.1:8000/

## 📁 Estructura del Proyecto

```
futbolfosil/
├── core/               # App principal (landing, panel, CRUD)
│   ├── views_crud.py  # Todas las vistas CRUD
│   └── templates/
│       └── core/
│           ├── landing.html
│           ├── panel.html
│           └── crud/   # 20+ templates CRUD
├── torneos/           # Gestión de torneos y partidos
├── equipos/           # Equipos, jugadores y transferencias
├── noticias/          # Sistema de noticias
├── publicidad/        # Publicidad y publicaciones
└── generar_datos_prueba.py  # Script de datos de prueba
```

## 🎨 Mejoras Implementadas

### ✅ Tarea 1: Formulario de Torneo Simplificado
- Reemplazado campo JSON confuso por inputs amigables
- Validación automática de puntos (Victoria ≥ Empate ≥ Derrota)
- Checkboxes para reglas de desempate

### ✅ Tarea 2: Landing para Usuarios Públicos
- Oculto links de admin/login cuando no está autenticado
- Navbar condicional según estado de sesión

### ✅ Tarea 3: Carrusel de Noticias/Publicidad
- Carrusel Bootstrap con noticias + publicidad
- Vista combinada con badges distintivos
- Transiciones suaves y controles personalizados

### ✅ Tarea 4: Sistema de Transferencias
- Modelo `Jugador` independiente (sin FK a Equipo)
- Modelo `TransferenciaJugador` para historial completo
- Métodos `equipo_actual()`, `numero_actual()`, `historial_equipos()`
- CRUD completo de transferencias en panel

### ✅ Tarea 5: Página de Noticias Rediseñada
- Búsqueda por texto
- Filtros por torneo y destacadas
- Grid moderno con cards hover
- Paginación (12 por página)
- Hero section con barra de búsqueda

### ✅ Tarea 6: Modelo de Publicaciones
- Nuevo modelo `Publicacion` (separado de `Publicidad`)
- CRUD completo en panel
- Integración en carrusel de landing

## 🔑 Credenciales de Acceso

**Usuario**: `admin`  
**Contraseña**: `admin123`

Panel administrativo: http://127.0.0.1:8000/panel/

## 📊 Funcionalidades del Panel

### Gestión de Torneos
- Crear/editar torneos con reglas personalizadas
- Asignar equipos participantes
- Generar fixture automático (liga o eliminatoria)

### Gestión de Transferencias
- Ver historial completo de transferencias
- Crear nuevas transferencias de jugadores
- Jugadores sin equipo destacados
- Editar y eliminar transferencias

### Registro de Partidos
- Editar resultados de partidos
- Registrar goles por jugador
- Asignar tarjetas amarillas/rojas

### Content Management
- Noticias con imagen y destacado
- Publicidad de patrocinadores
- Publicaciones institucionales

## 🎯 Flujos de Uso

### Crear un Nuevo Torneo
1. Panel → Gestionar Torneos → Crear
2. Llenar formulario (puntos, reglas de desempate)
3. Asignar equipos participantes
4. Generar fixture automático

### Transferir un Jugador
1. Panel → Transferencias → Crear
2. Seleccionar jugador y equipo destino
3. Asignar número de camiseta y fecha
4. El sistema cierra automáticamente la transferencia anterior

### Registrar Resultado de Partido
1. Panel → Gestionar Partidos
2. Editar partido jugado
3. Ingresar goles por equipo
4. Marcar como jugado y guardar

## 🛠️ Tecnologías Utilizadas

- **Backend**: Django 5.2.8, Python 3.13.5
- **Base de Datos**: SQLite (default), soporte para MySQL
- **Frontend**: Bootstrap 5.3.2, Bootstrap Icons, HTMX 1.9.10
- **Animaciones**: AOS (Animate On Scroll)
- **Notificaciones**: SweetAlert2

## 📝 Notas Importantes

- **Migraciones**: Todas las migraciones están aplicadas
- **Media Files**: Asegúrate de tener configurado `MEDIA_ROOT` y `MEDIA_URL`
- **Debug Mode**: Cambiar `DEBUG=False` en producción
- **Secret Key**: Generar nueva `DJANGO_SECRET_KEY` en producción

## 🐛 Troubleshooting

### Error: "no such table"
```bash
python manage.py migrate
```

### Error: Falta módulo
```bash
pip install -r requirements.txt
```

### Error: Media files no se muestran
Verificar que en `urls.py` principal esté:
```python
from django.conf import settings
from django.conf.urls.static import static

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

## 📞 Soporte

Para reportar bugs o sugerencias, crear un issue en el repositorio.

---

**Desarrollado con ❤️ para la comunidad del fútbol amateur**
