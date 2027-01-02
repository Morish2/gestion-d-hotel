from django.contrib import admin
from django.contrib.auth import views as auth
from django.urls import path
from reservations import views as v
from . import pages
from clients import espace

urlpatterns = [
    path("admin/", admin.site.urls),
    path("connexion/", auth.LoginView.as_view(), name="connexion"),
    path("deconnexion/", auth.LogoutView.as_view(), name="deconnexion"),
    path("", espace.accueil, name="accueil"),
    path("tableau/", v.tableau, name="tableau"),
    path("inscription/", espace.inscription, name="inscription"),
    path("reserver/", espace.reserver, name="reserver"),
    path("mes-reservations/", espace.mes_reservations, name="mes_reservations"),
    path("clients/", espace.clients_liste, name="clients_liste"),
    path("clients/nouveau/", espace.client_creer, name="client_creer"),
    path("clients/<int:pk>/modifier/", espace.client_modifier, name="client_modifier"),
    path("clients/<int:pk>/supprimer/", espace.client_supprimer, name="client_supprimer"),
    path("clients/<int:pk>/historique/", espace.client_historique, name="client_historique"),
    path("chambres/<int:pk>/nettoyee/", pages.nettoyee, name="nettoyee"),
    path("reservations/", v.liste, name="liste"),
    path("reservations/disponibilite/", v.disponibilite, name="disponibilite"),
    path("reservations/nouvelle/", v.editer, name="nouvelle"),
    path("reservations/<int:pk>/", v.detail, name="detail"),
    path("reservations/<int:pk>/modifier/", v.editer, name="modifier"),
    path("factures/", v.factures, name="factures"),
    path("factures/<int:pk>/", v.facture, name="facture"),
] + pages.urls
