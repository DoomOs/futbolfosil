# Futbol Fosil - AI Coding Agent Instructions

## Project Overview
Django 5+ football tournament management system with Function-Based Views (FBV), HTMX interactivity, and Bootstrap 5 UI. Educational project following Spanish conventions, modular architecture with 5 distinct apps.

## Architecture Patterns

### Multi-App Structure
- **core**: Landing page, auth, admin panel, CRUD operations for all models
- **torneos**: Tournament/match/events models (Torneo, Partido, Gol, Tarjeta, Lesion)
- **equipos**: Team/player models with **player transfer system** (Equipo, AsignacionTorneo, Jugador, TransferenciaJugador)
- **noticias**: News articles (Noticia)
- **publicidad**: Advertisements/sponsors (Publicidad)

### Key Design Decisions

#### Player Transfer System
Players are **independent entities** (not FK to teams). Current team determined by `TransferenciaJugador` model:
```python
# Get player's current team
jugador.equipo_actual()  # Returns Equipo or None
jugador.numero_actual()  # Returns jersey number
jugador.historial_equipos()  # Full transfer history
```
When creating new active transfer, previous transfers are automatically deactivated via `save()` override in `equipos/models.py:TransferenciaJugador`.

#### Tournament Assignment Pattern
Teams join tournaments via `AsignacionTorneo` (not direct FK). Supports states: ACTIVO, ELIMINADO, RETIRADO, SANCIONADO. This preserves historical data when teams withdraw.

#### Fixture Generation
Automatic round-robin algorithm in `torneos/utils.py:generar_fixture_liga()` supports odd/even teams (BYE handling), ida/vuelta (home/away). Called from `core/views_crud.py:torneo_generar_fixture()`.

#### Table Calculation
Live standings calculated via `torneos/utils.py:calcular_tabla_posiciones()`. Reads tournament rules from `Torneo.reglas` JSONField (puntos_victoria, puntos_empate). Called in views, not cached.

### View Patterns

**Dual View System:**
1. Public views: `torneos/views.py`, `equipos/views.py`, `noticias/views.py` (list/detail)
2. Admin CRUD: All in `core/views_crud.py` (login_required decorator)

**Query Optimization:**
Always use `.select_related()` for FK, `.prefetch_related()` for reverse FK/M2M:
```python
# Example from core/views.py:landing()
Partido.objects.filter(...).select_related('local__equipo', 'visitante__equipo')
```

**HTMX Integration:**
Dynamic tournament selector on landing page loads via HTMX. Partials in `core/templates/core/partials/`.

## Developer Workflows

### Database Migrations
```powershell
python manage.py makemigrations
python manage.py migrate
```
**Critical:** After model changes, run both commands. Migration files in `*/migrations/`.

### Running Dev Server
```powershell
# Activate venv first (Windows PowerShell)
.\.venv\Scripts\Activate.ps1
python manage.py runserver
```

### Creating Test Data
Execute `scripts/seed_data.py` or use `python manage.py shell`. No Django fixtures - manual creation via ORM.

### Common Tasks
- **New CRUD:** Add to `core/views_crud.py` + template in `core/templates/crud/`
- **New model:** Create in app's `models.py`, add form in `forms.py`, register in `admin.py`
- **New route:** App's `urls.py`, include in `futbolfosil/urls.py`

## Critical Conventions

### Spanish Language
- All UI text, variable names, model verbose_names in Spanish
- Comments/docstrings in Spanish
- Exception: Python keywords, Django conventions (e.g., `verbose_name`)

### Middleware Usage
`core/middleware.py:AdminStaffRestrictionMiddleware` blocks non-staff from `/admin/`. Must be **after** `AuthenticationMiddleware` in `MIDDLEWARE` list.

### Media/Static Files
- Images uploaded to `media/{escudos,jugadores,noticias,publicidad}/` with UUID filenames (see `equipos/models.py` helper functions)
- Static files in `{app}/static/{app}/`
- Dev mode: `MEDIA_URL` served via `django.conf.urls.static`

### Forms & Messages
- All forms inherit Bootstrap 5 classes (crispy forms not used)
- **DateInput widgets MUST include `format='%Y-%m-%d'`** for HTML5 date inputs to display correctly in edit mode
  ```python
  'fecha': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}, format='%Y-%m-%d')
  ```
- Select2 library integrated for searchable dropdowns (gol/tarjeta forms use dynamic filtering)
- Success/error messages via `django.contrib.messages` + SweetAlert2 in `templates/base.html`
- CSRF token required on all POST forms

### Template Inheritance
Base template: `templates/base.html` (Bootstrap 5.3.2, HTMX 1.9.10, SweetAlert2 11, Bootstrap Icons)
```django
{% extends 'base.html' %}
{% block title %}Título{% endblock %}
{% block content %}...{% endblock %}
```

## Integration Points

### URL Structure
```
/                    → core:landing (landing page)
/login/              → core:login
/panel/              → core:panel (requires auth)
/torneos/            → torneos:lista
/torneos/<id>/       → torneos:detalle
/equipos/            → equipos:lista
/equipos/<id>/       → equipos:detalle
/noticias/           → noticias:lista
/noticias/<id>/      → noticias:detalle
/admin/              → Django admin (staff only)
```

### Database
SQLite default (`db.sqlite3`). Production: MySQL/PostgreSQL via `.env` (see `futbolfosil/settings.py` - checks `DB_ENGINE` env var).

### Environment Config
`.env` file (optional) for:
- `DJANGO_SECRET_KEY`
- `DJANGO_DEBUG`
- `DJANGO_ALLOWED_HOSTS`
- `DB_ENGINE`, `DB_NAME`, `DB_USER`, etc.

Uses `python-dotenv`. Example: `settings_production_example.py`.

## Testing Approach
Tests in `{app}/tests.py`. Run with `python manage.py test [app_name]`. Currently minimal test coverage - project is educational/prototyping phase.

## Common Pitfalls

1. **Don't FK players to teams** - Use `TransferenciaJugador` for team assignment
2. **Don't FK teams to tournaments directly** - Use `AsignacionTorneo`
3. **Don't use partido.local/visitante directly for Equipo queries** - These are `AsignacionTorneo` instances, use `.equipo` property (e.g., `partido.local.equipo`)
4. **Don't forget `select_related`** - Views have N+1 query problems without it
5. **Middleware order matters** - `AdminStaffRestrictionMiddleware` must be last
6. **JSONField defaults** - Use `default=dict`, not `default={}` (mutable default)
7. **File uploads** - Use custom `upload_to` functions with UUID, not plain strings
8. **Landing page stats** - Query filters by `activo=True` and `mostrar_en_portada=True`
9. **DateInput format required** - Always add `format='%Y-%m-%d'` to DateInput widgets with `type='date'`

## References
- Key files: `core/views_crud.py` (all CRUD logic), `torneos/utils.py` (algorithms), `equipos/models.py` (transfer system)
- Architecture docs: `ESTRUCTURA_PROYECTO.md`, `INSTRUCCIONES.md`
- Quick commands: `COMANDOS_RAPIDOS.md`
