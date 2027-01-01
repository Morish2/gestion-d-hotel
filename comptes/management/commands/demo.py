from django.core.management.base import BaseCommand
from chambres.models import Chambre, TypeChambre
from clients.models import Client
from comptes.models import Utilisateur
from facturation.models import Service

class Command(BaseCommand):
    help = "Crée les comptes et les données de démonstration"

    def handle(self, *args, **options):
        for nom, role in (("gerant", "admin"), ("reception", "reception")):
            if not Utilisateur.objects.filter(username=nom).exists():
                Utilisateur.objects.create_user(nom, password="Demo-Hotel-2027", role=role, is_superuser=role == "admin", is_staff=role == "admin")
        if not TypeChambre.objects.exists():
            for nom, cap, prix, numeros in (("Simple", 1, 20000, ("101", "102")), ("Double", 2, 35000, ("201", "202"))):
                t = TypeChambre.objects.create(nom=nom, capacite=cap, prix_nuit=prix)
                for n in numeros:
                    Chambre.objects.create(numero=n, type=t, etage=int(n[0]))
            Client.objects.create(nom="Diop", prenom="Awa", telephone="770000000", numero_piece="DEMO-1")
            Service.objects.create(nom="Petit-déjeuner", prix=3000)
            Service.objects.create(nom="Blanchisserie", prix=2000)
        self.stdout.write("Comptes : gerant et reception, mot de passe Demo-Hotel-2027")
