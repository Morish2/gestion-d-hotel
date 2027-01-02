from django.urls import path
from config import crud
from clients import espace

urlpatterns = [
    path('', crud.liste, {'modele': 'clients'}, name='clients_liste'),
    path('<int:pk>/', espace.detail, name='client_detail'),
]
