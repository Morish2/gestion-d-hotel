from django.urls import path
from reservations import views

urlpatterns = [
    path('', views.liste, name='reservations_liste'),
    path('nouvelle/', views.creer, name='reservation_creer'),
    path('<int:pk>/check-in/', views.check_in, name='reservation_check_in'),
    path('<int:pk>/check-out/', views.check_out, name='reservation_check_out'),
    path('disponibilite/', views.disponibilite, name='disponibilite'),
]
