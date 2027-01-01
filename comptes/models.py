from django.contrib.auth.models import AbstractUser
from django.db import models

class Utilisateur(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = "admin", "Administrateur"
        RECEPTION = "reception", "Réceptionniste"
        CLIENT = "client", "Client"

    role = models.CharField(max_length=10, choices=Role.choices, default=Role.CLIENT)
    telephone = models.CharField(max_length=20, blank=True)

    @property
    def est_personnel(self):
        return self.is_superuser or self.role in (self.Role.ADMIN, self.Role.RECEPTION)
