"""Pages destinées aux clients."""
from django import forms
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.shortcuts import redirect, render
from django.utils import timezone
from django.utils.dateparse import parse_date
from chambres.models import Chambre
from comptes.models import Utilisateur
from reservations.models import Reservation
from reservations.views import tableau
from .models import Client

class InscriptionForm(UserCreationForm):
    nom = forms.CharField(max_length=80)
    prenom = forms.CharField(label="Prénom", max_length=80)
    telephone = forms.CharField(label="Téléphone", max_length=20)
    email = forms.EmailField(required=False)
    numero_piece = forms.CharField(label="Numéro de pièce d’identité", max_length=40)

    class Meta:
        model = Utilisateur
        fields = ["username"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for champ in self.fields.values():
            champ.widget.attrs["class"] = "form-control"

    @transaction.atomic
    def save(self):
        u = super().save(commit=False)
        u.role = Utilisateur.Role.CLIENT
        u.save()
        d = self.cleaned_data
        Client.objects.create(utilisateur=u, **{c: d[c] for c in ("nom", "prenom", "telephone", "email", "numero_piece")})
        return u

def inscription(request):
    if request.user.is_authenticated:
        return redirect("accueil")
    form = InscriptionForm(request.POST or None)
    if form.is_valid():
        login(request, form.save())
        return redirect("reserver")
    return render(request, "form.html", {"titre": "Créer un compte", "form": form, "bouton": "Créer mon compte"})

def accueil(request):
    if request.user.is_authenticated and not request.user.est_personnel:
        return redirect("mes_reservations")
    return tableau(request)

def mon_client(request):
    client = Client.objects.filter(utilisateur=request.user).first() if request.user.is_authenticated else None
    if not client:
        raise PermissionDenied
    return client

def reserver(request):
    params = request.POST if request.method == "POST" else request.GET
    try:
        a, d = parse_date(params.get("arrivee", "")), parse_date(params.get("depart", ""))
    except ValueError:
        a = d = None
    valides = bool(a and d and timezone.localdate() <= a < d)
    if (a or d) and not valides:
        messages.error(request, "Choisissez une arrivée à partir d’aujourd’hui et un départ après l’arrivée.")
    chambres = Chambre.objects.none()
    if valides:
        prises = Reservation.objects.filter(statut__in=Reservation.ACTIFS, date_arrivee__lt=d, date_depart__gt=a)
        chambres = Chambre.objects.filter(actif=True).exclude(etat="maintenance").exclude(pk__in=prises.values("chambre"))
    if request.method == "POST":
        client = mon_client(request)
        try:
            chambre = chambres.filter(pk=int(request.POST.get("chambre", ""))).first()
            personnes = int(request.POST.get("nb_personnes", ""))
            if not chambre or personnes < 1:
                raise ValueError
            Reservation(client=client, chambre=chambre, date_arrivee=a, date_depart=d,
                        nb_personnes=personnes, cree_par=request.user).enregistrer()
            messages.success(request, "Réservation enregistrée.")
            return redirect("mes_reservations")
        except ValueError:
            messages.error(request, "Cette demande n’est pas valide. Relancez la recherche.")
        except ValidationError as e:
            messages.error(request, " ".join(e.messages))
    return render(request, "reserver.html", {"chambres": chambres, "a": a, "d": d, "valides": valides})

def mes_reservations(request):
    if not request.user.is_authenticated:
        return redirect("connexion")
    return render(request, "mes_reservations.html", {"reservations": mon_client(request).reservation_set.order_by("-date_arrivee")})
