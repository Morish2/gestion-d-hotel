from django.core.validators import MinValueValidator
from django.db import models

POSITIF = [MinValueValidator(1)]

class Service(models.Model):
    nom = models.CharField(max_length=80)
    prix = models.PositiveIntegerField(validators=POSITIF)
    actif = models.BooleanField(default=True)

    def __str__(self):
        return self.nom

class Consommation(models.Model):
    reservation = models.ForeignKey("reservations.Reservation", on_delete=models.PROTECT)
    service = models.ForeignKey(Service, on_delete=models.PROTECT)
    quantite = models.PositiveIntegerField(default=1, validators=POSITIF)
    prix_unitaire = models.PositiveIntegerField(validators=POSITIF)
    date = models.DateTimeField(auto_now_add=True)

class Facture(models.Model):
    numero = models.CharField(max_length=20, unique=True)
    reservation = models.OneToOneField("reservations.Reservation", on_delete=models.PROTECT)
    date_emission = models.DateTimeField(auto_now_add=True)
    montant_total = models.PositiveIntegerField()

class Paiement(models.Model):
    class Mode(models.TextChoices):
        ESPECES = "especes", "Espèces"
        CARTE = "carte", "Carte"
        MOBILE = "mobile", "Mobile money"

    reservation = models.ForeignKey("reservations.Reservation", on_delete=models.PROTECT)
    type = models.CharField(max_length=15, default="encaissement", choices=[("encaissement", "Encaissement"), ("remboursement", "Remboursement")])
    montant = models.PositiveIntegerField(validators=POSITIF)
    mode = models.CharField(max_length=10, choices=Mode.choices)
    date = models.DateTimeField(auto_now_add=True)
