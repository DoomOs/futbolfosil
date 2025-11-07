from django.urls import path
from . import views

app_name = 'publicidad'

urlpatterns = [
    path('', views.lista_publicidades, name='lista'),
]
