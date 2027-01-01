from django.conf import settings
from django.db import models

class Client(models.Model):
    utilisateur = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True)
    nom = models.CharField(max_length=80)
    prenom = models.CharField("prénom", max_length=80)
    telephone = models.CharField("téléphone", max_length=20)
    email = models.EmailField(blank=True)
    numero_piece = models.CharField("numéro de pièce", max_length=40)
    adresse = models.CharField(max_length=200, blank=True)
    actif = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.prenom} {self.nom}"
