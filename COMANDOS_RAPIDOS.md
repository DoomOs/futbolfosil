# 🚀 Comandos Rápidos - Futbol Fosil

## Configuración Inicial

```powershell
# 1. Crear y activar entorno virtual
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Crear migraciones y aplicar
python manage.py makemigrations
python manage.py migrate

# 4. Crear superusuario
python manage.py createsuperuser

# 5. Ejecutar servidor
python manage.py runserver
```

## Comandos de Desarrollo

```powershell
# Ejecutar servidor
python manage.py runserver

# Ejecutar en otro puerto
python manage.py runserver 8080

# Crear migraciones
python manage.py makemigrations

# Aplicar migraciones
python manage.py migrate

# Shell interactivo
python manage.py shell

# Tests
python manage.py test

# Tests de una app específica
python manage.py test core

# Tests con verbosidad
python manage.py test --verbosity=2
```

## Datos de Ejemplo

```powershell
# Poblar base de datos con datos de ejemplo
python manage.py shell < scripts/seed_data.py

# O manualmente en el shell
python manage.py shell
>>> exec(open('scripts/seed_data.py').read())
```

## Administración

```powershell
# Crear superusuario adicional
python manage.py createsuperuser

# Cambiar contraseña
python manage.py changepassword nombre_usuario

# Recolectar archivos estáticos (producción)
python manage.py collectstatic
```

## Base de Datos

```powershell
# Mostrar migraciones
python manage.py showmigrations

# Revertir migración
python manage.py migrate torneos 0001

# Limpiar base de datos (SQLite)
del db.sqlite3
python manage.py migrate

# Dump de datos (backup)
python manage.py dumpdata > backup.json

# Cargar datos desde backup
python manage.py loaddata backup.json
```

## Utilidades

```powershell
# Ver todas las rutas
python manage.py show_urls  # Requiere django-extensions

# Verificar problemas
python manage.py check

# Limpiar sesiones expiradas
python manage.py clearsessions

# Ver configuración actual
python manage.py diffsettings
```

## Git

```powershell
# Estado
git status

# Agregar cambios
git add .

# Commit
git commit -m "Descripción del cambio"

# Push
git push origin main

# Pull
git pull origin main
```

## Producción

```powershell
# Recolectar estáticos
python manage.py collectstatic --noinput

# Verificar configuración de producción
python manage.py check --deploy

# Crear backup de BD
python manage.py dumpdata --natural-foreign --natural-primary > backup_$(date +%Y%m%d).json
```

## Troubleshooting

```powershell
# Reinstalar dependencias
pip install --force-reinstall -r requirements.txt

# Limpiar caché de Python
py -m pip cache purge

# Ver versiones instaladas
pip list

# Verificar Django
python -m django --version
```

## Accesos Rápidos

- **Landing**: http://127.0.0.1:8000/
- **Login**: http://127.0.0.1:8000/login/
- **Panel**: http://127.0.0.1:8000/panel/
- **Torneos**: http://127.0.0.1:8000/torneos/
- **Equipos**: http://127.0.0.1:8000/equipos/
- **Noticias**: http://127.0.0.1:8000/noticias/
- **Admin**: http://127.0.0.1:8000/admin/
