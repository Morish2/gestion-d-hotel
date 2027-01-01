from django.core.validators import MinValueValidator
from django.db import models

class TypeChambre(models.Model):
    nom = models.CharField(max_length=50, unique=True)
    capacite = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    prix_nuit = models.PositiveIntegerField("prix par nuit (FCFA)", validators=[MinValueValidator(1)])
    description = models.TextField(blank=True)
    actif = models.BooleanField(default=True)

    def __str__(self):
        return self.nom

class Chambre(models.Model):
    class Etat(models.TextChoices):
        DISPONIBLE = "disponible", "Disponible"
        OCCUPEE = "occupee", "Occupée"
        NETTOYAGE = "nettoyage", "Nettoyage"
        MAINTENANCE = "maintenance", "Maintenance"

    numero = models.CharField(max_length=10, unique=True)
    type = models.ForeignKey(TypeChambre, on_delete=models.PROTECT)
    etage = models.IntegerField(default=0)
    etat = models.CharField(max_length=12, choices=Etat.choices, default=Etat.DISPONIBLE)
    actif = models.BooleanField("active", default=True)

    def __str__(self):
        return f"Chambre {self.numero} ({self.type})"
