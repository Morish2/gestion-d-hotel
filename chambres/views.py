from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Chambre
from .forms import ChambreForm


@login_required
def liste(request):
    statut = request.GET.get("statut", "")
    type_ = request.GET.get("type", "")
    chambres = Chambre.objects.all()
    if statut:
        chambres = chambres.filter(statut=statut)
    if type_:
        chambres = chambres.filter(type=type_)
    return render(request, "chambres_liste.html", {
        "chambres": chambres,
        "statut": statut,
        "type": type_,
        "statuts": Chambre.STATUTS,
        "types": Chambre.TYPES,
    })


@login_required
def creer(request):
    form = ChambreForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Chambre créée.")
        return redirect("chambres_liste")
    return render(request, "chambre_form.html", {"form": form, "titre": "Nouvelle chambre"})


@login_required
def modifier(request, pk):
    c = get_object_or_404(Chambre, pk=pk)
    form = ChambreForm(request.POST or None, instance=c)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Chambre modifiée.")
        return redirect("chambres_liste")
    return render(request, "chambre_form.html", {"form": form, "titre": f"Modifier chambre {c.numero}"})


@login_required
def supprimer(request, pk):
    c = get_object_or_404(Chambre, pk=pk)
    if request.method == "POST":
        c.delete()
        messages.success(request, "Chambre supprimée.")
        return redirect("chambres_liste")
    return render(request, "confirmer.html", {"objet": c, "retour": "chambres_liste"})


@login_required
def plan(request):
    etages = {}
    for c in Chambre.objects.all():
        etages.setdefault(c.etage, []).append(c)
    return render(request, "plan_hotel.html", {"etages": sorted(etages.items())})
