# Instrucciones de Instalación y Ejecución

## 📋 Pasos para ejecutar el proyecto

### 1. Verificar Python instalado
```powershell
python --version
```
Debe ser Python 3.12 o superior.

### 2. Crear entorno virtual
```powershell
python -m venv .venv
```

### 3. Activar entorno virtual
```powershell
.\.venv\Scripts\Activate.ps1
```

Si tienes error de permisos, ejecuta primero:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### 4. Actualizar pip e instalar dependencias
```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

### 5. Crear migraciones y aplicarlas
```powershell
python manage.py makemigrations
python manage.py migrate
```

### 6. Crear superusuario (para acceder al admin)
```powershell
python manage.py createsuperuser
```
Proporciona:
- Username
- Email (opcional)
- Password

### 7. Ejecutar servidor de desarrollo
```powershell
python manage.py runserver
```

### 8. Acceder a la aplicación

Abre tu navegador en:
- **Landing Page**: http://127.0.0.1:8000/
- **Login**: http://127.0.0.1:8000/login/
- **Panel**: http://127.0.0.1:8000/panel/ (requiere login)
- **Admin Django**: http://127.0.0.1:8000/admin/ (solo usuarios staff)

## 🧪 Ejecutar tests

```powershell
python manage.py test
```

Para tests de una app específica:
```powershell
python manage.py test core
python manage.py test torneos
```

## 📊 Datos de prueba

Para poblar la base de datos con datos de ejemplo, puedes usar el admin de Django:

1. Inicia sesión en `/admin/`
2. Crea torneos, equipos, jugadores
3. Asigna equipos a torneos
4. Crea partidos y registra resultados

O crea un fixture/script de datos iniciales (próximamente).

## 🔧 Comandos útiles

### Crear nueva migración
```powershell
python manage.py makemigrations
```

### Aplicar migraciones
```powershell
python manage.py migrate
```

### Crear superusuario adicional
```powershell
python manage.py createsuperuser
```

### Recolectar archivos estáticos (producción)
```powershell
python manage.py collectstatic
```

### Shell interactivo de Django
```powershell
python manage.py shell
```

### Ver todas las rutas disponibles
```powershell
python manage.py show_urls
```
(Requiere django-extensions: `pip install django-extensions`)

## 🐛 Solución de problemas

### Error: No module named 'PIL'
```powershell
pip install Pillow
```

### Error: Unable to open database file
Asegúrate de que tienes permisos de escritura en la carpeta del proyecto.

### Error: CSRF verification failed
Verifica que `{% csrf_token %}` esté presente en todos los formularios POST.

### Imágenes no se muestran
Verifica que:
1. `MEDIA_URL` y `MEDIA_ROOT` estén configurados en settings.py
2. Las URLs de media estén incluidas en desarrollo (ya configurado en urls.py)

## 📝 Notas adicionales

- Por defecto usa **SQLite** (archivo `db.sqlite3`)
- Para producción, considera usar **PostgreSQL**
- Las imágenes se guardan en la carpeta `media/`
- Los archivos estáticos se sirven desde `static/` en desarrollo

## 🚀 Despliegue en producción

Para despliegue, considera:
1. Cambiar `DEBUG = False` en settings.py
2. Configurar `ALLOWED_HOSTS`
3. Usar PostgreSQL en lugar de SQLite
4. Configurar servidor web (Nginx + Gunicorn)
5. Usar variables de entorno para SECRET_KEY
6. Configurar HTTPS

## 📞 Soporte

Si encuentras algún problema, revisa:
- La documentación oficial de Django: https://docs.djangoproject.com/
- Los logs del servidor de desarrollo
- Los mensajes de error en la consola
