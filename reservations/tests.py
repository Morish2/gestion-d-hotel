from datetime import timedelta
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone
from chambres.models import Chambre
from clients.models import Client
from comptes.models import Utilisateur
from facturation.models import Service
from .models import Reservation

class ReservationTests(TestCase):
    def setUp(self):
        call_command("demo", verbosity=0)
        self.jour = timezone.localdate()

    def reserver(self, debut=0, fin=2):
        r = Reservation(client=Client.objects.first(), chambre=Chambre.objects.get(numero="101"),
                        date_arrivee=self.jour + timedelta(debut), date_depart=self.jour + timedelta(fin),
                        cree_par=Utilisateur.objects.get(username="reception"))
        r.enregistrer()
        return r

    def test_conflit(self):
        self.reserver()
        with self.assertRaises(ValidationError):
            self.reserver(1, 3)
        self.reserver(2, 4)

    def test_sejour_complet(self):
        r = self.reserver()
        r.checkin()
        r.ajouter_consommation(Service.objects.get(nom="Petit-déjeuner"), 2)
        self.assertEqual(r.total, 46000)  # 2 nuits à 20000 + 6000
        with self.assertRaises(ValidationError):
            r.checkout()

    def test_pages(self):
        self.client.login(username="gerant", password="Demo-Hotel-2027")
        r = self.reserver()
        for url in ("/", "/chambres/", "/chambres/types/", "/clients/", "/factures/services/", "/personnel/",
                    "/reservations/", "/reservations/disponibilite/", "/factures/", f"/reservations/{r.pk}/"):
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_droits(self):
        self.client.login(username="reception", password="Demo-Hotel-2027")
        self.assertEqual(self.client.get("/personnel/").status_code, 403)
