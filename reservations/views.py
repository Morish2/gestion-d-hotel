from django.contrib import messages
from django.conf import settings
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.dateparse import parse_date
from chambres.models import Chambre
from config.acces import acces, est_admin
from facturation.models import Facture, Paiement, Service
from .forms import ReservationForm
from .models import Reservation

@acces()
def tableau(request):
    jour = timezone.localdate()
    mois = Paiement.objects.filter(date__year=jour.year, date__month=jour.month)
    return render(request, "tableau.html", {
        "libres": Chambre.objects.filter(etat="disponible").count(),
        "occupees": Chambre.objects.filter(etat="occupee").count(),
        "revenus": sum(p.montant if p.type == "encaissement" else -p.montant for p in mois),
        "arrivees": Reservation.objects.filter(date_arrivee=jour, statut="confirmee"),
        "nettoyage": Chambre.objects.filter(etat="nettoyage"),
        "departs": Reservation.objects.filter(date_depart=jour, statut="en_cours"),
    })

@acces()
def liste(request):
    return render(request, "liste.html", {"reservations": Reservation.objects.select_related("client", "chambre__type").order_by("-date_arrivee")})

@acces()
def disponibilite(request):
    try:
        a, d = parse_date(request.GET.get("arrivee", "")), parse_date(request.GET.get("depart", ""))
    except ValueError:
        a = d = None
    chambres = None
    if a and d and d > a:
        prises = Reservation.objects.filter(statut__in=Reservation.ACTIFS, date_arrivee__lt=d, date_depart__gt=a)
        chambres = Chambre.objects.filter(actif=True).exclude(etat="maintenance").exclude(pk__in=prises.values("chambre"))
    return render(request, "disponibilite.html", {"chambres": chambres, "a": a, "d": d})

@acces()
def editer(request, pk=None):
    objet = get_object_or_404(Reservation, pk=pk, statut__in=Reservation.ACTIFS) if pk else None
    initial = {"chambre": request.GET.get("chambre"), "date_arrivee": request.GET.get("arrivee"), "date_depart": request.GET.get("depart")}
    form = ReservationForm(request.POST or None, instance=objet, initial=None if pk else initial)
    if form.is_valid():
        r = form.save(commit=False)
        if not pk:
            r.cree_par = request.user
        elif "chambre" in form.changed_data:
            r.prix_nuit = r.chambre.type.prix_nuit
        try:
            r.enregistrer()
            return redirect("detail", r.pk)
        except ValidationError as e:
            form.add_error(None, e)
    return render(request, "form.html", {"titre": "Réservation", "form": form, "bouton": "Enregistrer la réservation"})

@acces()
def detail(request, pk):
    r = get_object_or_404(Reservation, pk=pk)
    if request.method == "POST":
        p = request.POST
        action = p.get("action")
        try:
            if action == "checkin":
                r.checkin()
            elif action == "checkout":
                r.checkout(forcer=bool(p.get("forcer")) and est_admin(request.user))
            elif action == "annuler":
                r.annuler()
            elif action == "absent":
                if timezone.localdate() < r.date_arrivee:
                    raise ValidationError("La date d’arrivée n’est pas encore atteinte.")
                r.annuler(Reservation.Statut.NON_PRESENTEE)
            elif action == "consommer":
                service = Service.objects.filter(pk=p.get("service") or None, actif=True).first()
                if not service:
                    raise ValidationError("Choisissez un service.")
                r.ajouter_consommation(service, p.get("quantite"))
            elif action in ("encaissement", "remboursement"):
                r.payer(action, p.get("montant"), p.get("mode"))
        except ValidationError as e:
            messages.error(request, " ".join(e.messages))
        return redirect("detail", pk)
    return render(request, "detail.html", {"r": r, "modes": Paiement.Mode.choices,
                  "services": Service.objects.filter(actif=True), "admin": est_admin(request.user)})

@acces()
def factures(request):
    return render(request, "factures.html", {"factures": Facture.objects.order_by("-date_emission")})

@acces()
def facture(request, pk):
    return render(request, "facture.html", {"f": get_object_or_404(Facture, pk=pk), "hotel": settings.HOTEL})
