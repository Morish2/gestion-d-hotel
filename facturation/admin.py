from django.contrib import admin
from .models import Consommation, Facture, Paiement, Service

for modele in (Service, Consommation, Facture, Paiement):
    admin.site.register(modele)
