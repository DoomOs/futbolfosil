from django.urls import path
from . import views

app_name = 'torneos'

urlpatterns = [
    path('', views.lista_torneos, name='lista'),
    path('<int:pk>/', views.detalle_torneo, name='detalle'),
    path('<int:pk>/fixture/', views.fixture_torneo, name='fixture'),  # HTMX partial
]
