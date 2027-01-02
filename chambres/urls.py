from django.urls import path
from . import views

urlpatterns = [
    path("", views.liste, name="chambres_liste"),
    path("nouvelle/", views.creer, name="chambre_creer"),
    path("<int:pk>/modifier/", views.modifier, name="chambre_modifier"),
    path("<int:pk>/supprimer/", views.supprimer, name="chambre_supprimer"),
    path("plan/", views.plan, name="plan_hotel"),
]
