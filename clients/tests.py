from datetime import timedelta
from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone
from chambres.models import Chambre
from reservations.models import Reservation

class EspaceClientTests(TestCase):
    def test_parcours(self):
        call_command("demo", verbosity=0)
        r = self.client.post("/inscription/", {"username": "fatou", "password1": "Sejour-Test-2027", "password2": "Sejour-Test-2027",
                             "nom": "Fall", "prenom": "Fatou", "telephone": "771111111", "numero_piece": "X1"})
        self.assertRedirects(r, "/reserver/")
        jour = timezone.localdate()
        self.client.post("/reserver/", {"arrivee": jour, "depart": jour + timedelta(2), "nb_personnes": 1,
                         "chambre": Chambre.objects.get(numero="101").pk})
        self.assertEqual(Reservation.objects.get().client.nom, "Fall")
        self.assertEqual(self.client.get("/mes-reservations/").status_code, 200)
        self.assertEqual(self.client.get("/clients/").status_code, 403)
