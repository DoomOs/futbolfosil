# ✅ CHECKLIST DE VERIFICACIÓN PRE-EJECUCIÓN

Antes de ejecutar `python manage.py runserver`, verifica que estos archivos/carpetas existan:

## 📁 Estructura Principal

- [x] `manage.py` - Script principal de Django
- [x] `requirements.txt` - Dependencias del proyecto
- [x] `.gitignore` - Configuración de Git
- [x] `README.md` - Documentación principal

## 📁 Paquete Principal (futbolfosil/)

- [x] `futbolfosil/__init__.py`
- [x] `futbolfosil/settings.py` - Configuración
- [x] `futbolfosil/urls.py` - URLs globales
- [x] `futbolfosil/wsgi.py` - WSGI
- [x] `futbolfosil/asgi.py` - ASGI

## 📁 Apps Django

### core/
- [x] `core/__init__.py`
- [x] `core/models.py`
- [x] `core/views.py`
- [x] `core/urls.py`
- [x] `core/forms.py`
- [x] `core/admin.py`
- [x] `core/middleware.py`
- [x] `core/templates/core/`

### torneos/
- [x] `torneos/__init__.py`
- [x] `torneos/models.py`
- [x] `torneos/views.py`
- [x] `torneos/urls.py`
- [x] `torneos/forms.py`
- [x] `torneos/admin.py`
- [x] `torneos/utils.py`
- [x] `torneos/templates/torneos/`

### equipos/
- [x] `equipos/__init__.py`
- [x] `equipos/models.py`
- [x] `equipos/views.py`
- [x] `equipos/urls.py`
- [x] `equipos/forms.py`
- [x] `equipos/admin.py`
- [x] `equipos/templates/equipos/`

### noticias/
- [x] `noticias/__init__.py`
- [x] `noticias/models.py`
- [x] `noticias/views.py`
- [x] `noticias/urls.py`
- [x] `noticias/forms.py`
- [x] `noticias/admin.py`
- [x] `noticias/templates/noticias/`

### publicidad/
- [x] `publicidad/__init__.py`
- [x] `publicidad/models.py`
- [x] `publicidad/views.py`
- [x] `publicidad/urls.py`
- [x] `publicidad/forms.py`
- [x] `publicidad/admin.py`
- [x] `publicidad/templates/publicidad/`

## 📁 Templates y Static

- [x] `templates/` - Carpeta de templates globales
- [x] `templates/base.html` - Template base
- [x] `static/` - Carpeta de archivos estáticos
- [x] `media/` - Carpeta para uploads

## 📁 Scripts y Documentación

- [x] `scripts/seed_data.py` - Datos de ejemplo
- [x] `INSTRUCCIONES.md` - Guía paso a paso
- [x] `COMANDOS_RAPIDOS.md` - Comandos útiles
- [x] `ESTRUCTURA_PROYECTO.md` - Árbol del proyecto
- [x] `PROYECTO_COMPLETADO.md` - Resumen completo
- [x] `ROADMAP.md` - Funcionalidades futuras
- [x] `RESUMEN_EJECUTIVO.md` - Resumen ejecutivo

## 🔍 Verificación de Configuración

### En `futbolfosil/settings.py` verifica:

- [x] `INSTALLED_APPS` incluye: core, torneos, equipos, noticias, publicidad
- [x] `MIDDLEWARE` incluye: core.middleware.AdminStaffRestrictionMiddleware
- [x] `TEMPLATES` DIRS incluye: BASE_DIR / 'templates'
- [x] `STATIC_URL` y `MEDIA_URL` configurados
- [x] `LOGIN_URL`, `LOGIN_REDIRECT_URL`, `LOGOUT_REDIRECT_URL` configurados

### En `futbolfosil/urls.py` verifica:

- [x] Include de core.urls en ''
- [x] Include de torneos.urls en 'torneos/'
- [x] Include de equipos.urls en 'equipos/'
- [x] Include de noticias.urls en 'noticias/'
- [x] Include de publicidad.urls en 'publicidad/'
- [x] Path de 'admin/'
- [x] Configuración de media files

## ⚠️ Antes de Ejecutar

### Paso 1: Verificar Python
```powershell
python --version
```
Debe ser 3.12 o superior.

### Paso 2: Crear entorno virtual
```powershell
python -m venv .venv
```

### Paso 3: Activar entorno virtual
```powershell
.\.venv\Scripts\Activate.ps1
```

### Paso 4: Instalar dependencias
```powershell
pip install -r requirements.txt
```

### Paso 5: Verificar instalación
```powershell
pip list
```
Debe incluir: Django==5.0, Pillow==10.2.0, psycopg2-binary==2.9.9

### Paso 6: Crear migraciones
```powershell
python manage.py makemigrations
```
Debe crear migraciones para: core, torneos, equipos, noticias, publicidad

### Paso 7: Aplicar migraciones
```powershell
python manage.py migrate
```
Debe aplicar todas las migraciones sin errores.

### Paso 8: Crear superusuario
```powershell
python manage.py createsuperuser
```

### Paso 9: Poblar datos (opcional)
```powershell
python manage.py shell < scripts/seed_data.py
```

### Paso 10: Ejecutar servidor
```powershell
python manage.py runserver
```

## 🌐 Verificación de Rutas

Una vez ejecutando el servidor, verifica en tu navegador:

- [ ] http://127.0.0.1:8000/ - Landing page
- [ ] http://127.0.0.1:8000/login/ - Login
- [ ] http://127.0.0.1:8000/torneos/ - Lista de torneos
- [ ] http://127.0.0.1:8000/equipos/ - Lista de equipos
- [ ] http://127.0.0.1:8000/noticias/ - Lista de noticias
- [ ] http://127.0.0.1:8000/admin/ - Admin de Django

Después de hacer login:
- [ ] http://127.0.0.1:8000/panel/ - Panel administrativo

## ✅ Todo Listo

Si todas las verificaciones pasan, el proyecto está listo para usar.

## 🐛 Problemas Comunes

### Error: No module named 'django'
**Solución**: Activa el entorno virtual y ejecuta `pip install -r requirements.txt`

### Error: No such table
**Solución**: Ejecuta `python manage.py migrate`

### Error: Permission denied al activar venv
**Solución**: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

### Error: CSRF verification failed
**Solución**: Verifica que `{% csrf_token %}` esté en los formularios

### Error: No module named 'PIL'
**Solución**: `pip install Pillow`

## 📞 Ayuda

Si tienes problemas, revisa:
1. `INSTRUCCIONES.md` - Guía detallada
2. `COMANDOS_RAPIDOS.md` - Comandos útiles
3. Logs del servidor en la terminal
4. Documentación de Django: https://docs.djangoproject.com/

---

**¡Éxito! El proyecto está completo y listo para ejecutar.** 🎉
