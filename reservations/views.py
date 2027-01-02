from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from .models import Reservation
from .forms import ReservationForm
from chambres.models import Chambre
from facturation.models import Facture


@login_required
def tableau(request):
    return render(request, "tableau.html", {
        "nb_chambres": Chambre.objects.count(),
        "nb_libres": Chambre.objects.filter(statut="libre").count(),
        "nb_occupees": Chambre.objects.filter(statut="occupee").count(),
        "nb_reservations": Reservation.objects.count(),
        "nb_factures": Facture.objects.count(),
    })


@login_required
def liste(request):
    return render(request, "liste.html", {"reservations": Reservation.objects.select_related("client", "chambre")})


@login_required
def detail(request, pk):
    r = get_object_or_404(Reservation, pk=pk)
    return render(request, "detail.html", {"reservation": r})


@login_required
def editer(request, pk=None):
    r = get_object_or_404(Reservation, pk=pk) if pk else None
    form = ReservationForm(request.POST or None, instance=r)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Réservation enregistrée.")
        return redirect("liste")
    return render(request, "form.html", {"form": form, "reservation": r})


@login_required
def disponibilite(request):
    return render(request, "disponibilite.html", {"chambres": Chambre.objects.all()})


@login_required
def factures(request):
    return render(request, "factures.html", {"factures": Facture.objects.select_related("reservation__client")})


@login_required
def facture(request, pk):
    f = get_object_or_404(Facture, pk=pk)
    return render(request, "facture.html", {"facture": f})


@login_required
def checkin(request, pk):
    r = get_object_or_404(Reservation, pk=pk)
    r.statut = "en_cours"
    r.save()
    r.chambre.statut = "occupee"
    r.chambre.save()
    messages.success(request, f"Check-in effectué pour {r.client}.")
    return redirect("detail", pk=r.pk)


@login_required
def checkout(request, pk):
    r = get_object_or_404(Reservation, pk=pk)
    r.statut = "terminee"
    r.save()
    r.chambre.statut = "libre"
    r.chambre.save()
    if not hasattr(r, "facture"):
        Facture.objects.create(reservation=r, montant=r.montant)
    messages.success(request, f"Check-out effectué. Facture générée.")
    return redirect("detail", pk=r.pk)


@login_required
def basculer_facture(request, pk):
    f = get_object_or_404(Facture, pk=pk)
    f.statut = "payee" if f.statut == "impayee" else "impayee"
    f.save()
    messages.success(request, f"Facture #{f.pk} marquée {f.get_statut_display()}.")
    return redirect("facture", pk=f.pk)
