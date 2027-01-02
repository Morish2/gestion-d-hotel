from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from .models import Client
from .forms import ClientForm
from reservations.models import Reservation
from chambres.models import Chambre


def accueil(request):
    return render(request, "client.html")


def inscription(request):
    return render(request, "client.html")


def reserver(request):
    chambres = Chambre.objects.filter(statut="libre")
    if request.method == "POST":
        chambre = get_object_or_404(Chambre, pk=request.POST.get("chambre"))
        arrivee = request.POST.get("date_arrivee")
        depart = request.POST.get("date_depart")
        nom = request.POST.get("nom", "").strip()
        prenom = request.POST.get("prenom", "").strip()
        telephone = request.POST.get("telephone", "").strip()
        email = request.POST.get("email", "").strip()
        if not (nom and prenom and telephone and arrivee and depart):
            messages.error(request, "Tous les champs obligatoires doivent être remplis.")
        elif depart <= arrivee:
            messages.error(request, "La date de départ doit être après la date d'arrivée.")
        else:
            client, _ = Client.objects.get_or_create(
                telephone=telephone,
                defaults={"nom": nom, "prenom": prenom, "email": email},
            )
            conflit = Reservation.objects.filter(
                chambre=chambre,
                statut__in=["en_attente", "confirmee", "en_cours"],
                date_arrivee__lt=depart,
                date_depart__gt=arrivee,
            ).exists()
            if conflit:
                messages.error(request, "Cette chambre n'est pas disponible sur ces dates.")
            else:
                Reservation.objects.create(
                    client=client, chambre=chambre,
                    date_arrivee=arrivee, date_depart=depart,
                    statut="en_attente",
                )
                messages.success(request, "Réservation enregistrée. Nous vous contacterons pour confirmation.")
                return redirect("accueil")
    return render(request, "reserver.html", {"chambres": chambres})


def mes_reservations(request):
    reservations = []
    if request.user.is_authenticated:
        reservations = Reservation.objects.filter(client__email=request.user.email).select_related("chambre")
    return render(request, "mes_reservations.html", {"reservations": reservations})


@login_required
def clients_liste(request):
    return render(request, "liste_crud.html", {"clients": Client.objects.all()})


@login_required
def client_creer(request):
    form = ClientForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Client créé.")
        return redirect("clients_liste")
    return render(request, "client_form.html", {"form": form, "titre": "Nouveau client"})


@login_required
def client_modifier(request, pk):
    c = get_object_or_404(Client, pk=pk)
    form = ClientForm(request.POST or None, instance=c)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Client modifié.")
        return redirect("clients_liste")
    return render(request, "client_form.html", {"form": form, "titre": f"Modifier {c}"})


@login_required
def client_supprimer(request, pk):
    c = get_object_or_404(Client, pk=pk)
    if request.method == "POST":
        c.delete()
        messages.success(request, "Client supprimé.")
        return redirect("clients_liste")
    return render(request, "confirmer.html", {"objet": c, "retour": "clients_liste"})


@login_required
def client_historique(request, pk):
    c = get_object_or_404(Client, pk=pk)
    sejours = c.reservations.select_related("chambre").order_by("-date_arrivee")
    return render(request, "client_historique.html", {"client": c, "sejours": sejours})
