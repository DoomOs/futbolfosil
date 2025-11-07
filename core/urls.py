from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from . import views_crud

app_name = 'core'

urlpatterns = [
    path('', views.landing, name='landing'),
    path('login/', auth_views.LoginView.as_view(template_name='core/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('panel/', views.panel, name='panel'),
    
    # CRUD Torneos
    path('panel/torneos/', views_crud.torneo_list, name='torneo_list'),
    path('panel/torneos/crear/', views_crud.torneo_create, name='torneo_create'),
    path('panel/torneos/<int:pk>/editar/', views_crud.torneo_edit, name='torneo_edit'),
    path('panel/torneos/<int:pk>/eliminar/', views_crud.torneo_delete, name='torneo_delete'),
    path('panel/torneos/<int:pk>/asignar-equipos/', views_crud.torneo_asignar_equipos, name='torneo_asignar_equipos'),
    path('panel/asignaciones/<int:pk>/eliminar/', views_crud.asignacion_delete, name='asignacion_delete'),
    path('panel/torneos/<int:pk>/generar-fixture/', views_crud.torneo_generar_fixture, name='torneo_generar_fixture'),
    path('panel/torneos/<int:pk>/eliminar-partidos/', views_crud.torneo_eliminar_partidos, name='torneo_eliminar_partidos'),
    
    # CRUD Equipos y Jugadores
    path('panel/equipos/', views_crud.equipo_list, name='equipo_list'),
    path('panel/equipos/crear/', views_crud.equipo_create, name='equipo_create'),
    path('panel/equipos/<int:pk>/editar/', views_crud.equipo_edit, name='equipo_edit'),
    path('panel/equipos/<int:pk>/eliminar/', views_crud.equipo_delete, name='equipo_delete'),
    path('panel/equipos/<int:equipo_pk>/jugadores/crear/', views_crud.jugador_create, name='jugador_create'),
    path('panel/jugadores/<int:pk>/editar/', views_crud.jugador_edit, name='jugador_edit'),
    path('panel/jugadores/<int:pk>/eliminar/', views_crud.jugador_delete, name='jugador_delete'),
    
    # CRUD Transferencias
    path('panel/transferencias/', views_crud.transferencia_list, name='transferencia_list'),
    path('panel/transferencias/crear/', views_crud.transferencia_create, name='transferencia_create'),
    path('panel/transferencias/<int:pk>/editar/', views_crud.transferencia_edit, name='transferencia_edit'),
    path('panel/transferencias/<int:pk>/eliminar/', views_crud.transferencia_delete, name='transferencia_delete'),
    
    # CRUD Noticias
    path('panel/noticias/', views_crud.noticia_list, name='noticia_list'),
    path('panel/noticias/crear/', views_crud.noticia_create, name='noticia_create'),
    path('panel/noticias/<int:pk>/editar/', views_crud.noticia_edit, name='noticia_edit'),
    path('panel/noticias/<int:pk>/eliminar/', views_crud.noticia_delete, name='noticia_delete'),
    
    # CRUD Partidos y Resultados
    path('panel/partidos/', views_crud.partido_list, name='partido_list'),
    path('panel/partidos/crear/', views_crud.partido_create, name='partido_create'),
    path('panel/partidos/<int:pk>/editar/', views_crud.partido_edit, name='partido_edit'),
    path('panel/partidos/<int:pk>/eliminar/', views_crud.partido_delete, name='partido_delete'),
    path('panel/partidos/<int:partido_pk>/goles/crear/', views_crud.gol_create, name='gol_create'),
    path('panel/goles/<int:pk>/eliminar/', views_crud.gol_delete, name='gol_delete'),
    path('panel/partidos/<int:partido_pk>/tarjetas/crear/', views_crud.tarjeta_create, name='tarjeta_create'),
    path('panel/tarjetas/<int:pk>/eliminar/', views_crud.tarjeta_delete, name='tarjeta_delete'),
    
    # CRUD Publicidad
    path('panel/publicidad/', views_crud.publicidad_list, name='publicidad_list'),
    path('panel/publicidad/crear/', views_crud.publicidad_create, name='publicidad_create'),
    path('panel/publicidad/<int:pk>/editar/', views_crud.publicidad_edit, name='publicidad_edit'),
    path('panel/publicidad/<int:pk>/eliminar/', views_crud.publicidad_delete, name='publicidad_delete'),
]
