from django.urls import path
from config import crud
from facturation import views

urlpatterns = [
    path('', crud.liste, {'modele': 'facturation'}, name='facturation_liste'),
    path('<int:pk>/', views.detail, name='facture_detail'),
]
