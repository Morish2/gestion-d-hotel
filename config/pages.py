from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from chambres.models import Chambre
from reservations.models import Reservation
from facturation.models import Facture
from clients.models import Client


@login_required
def accueil(request):
    context = {
        'nb_chambres': Chambre.objects.count(),
        'nb_clients': Client.objects.count(),
        'nb_reservations': Reservation.objects.count(),
        'nb_factures': Facture.objects.count(),
    }
    return render(request, 'tableau.html', context)
