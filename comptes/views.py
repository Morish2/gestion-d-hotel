from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from config.acces import role_requis
from .models import Profil
from .forms import PersonnelForm


@login_required
@role_requis("gerant")
def personnel_liste(request):
    users = User.objects.select_related("profil").all()
    return render(request, "personnel_liste.html", {"users": users})


@login_required
@role_requis("gerant")
def personnel_creer(request):
    form = PersonnelForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        u = User.objects.create_user(
            username=form.cleaned_data["username"],
            password=form.cleaned_data["password"],
            first_name=form.cleaned_data["first_name"],
            last_name=form.cleaned_data["last_name"],
            email=form.cleaned_data["email"],
        )
        Profil.objects.create(user=u, role=form.cleaned_data["role"])
        messages.success(request, "Utilisateur créé.")
        return redirect("personnel_liste")
    return render(request, "personnel_form.html", {"form": form, "titre": "Nouvel utilisateur"})


@login_required
@role_requis("gerant")
def personnel_modifier(request, pk):
    u = get_object_or_404(User, pk=pk)
    form = PersonnelForm(request.POST or None, user=u)
    if request.method == "POST" and form.is_valid():
        u.username = form.cleaned_data["username"]
        u.first_name = form.cleaned_data["first_name"]
        u.last_name = form.cleaned_data["last_name"]
        u.email = form.cleaned_data["email"]
        if form.cleaned_data["password"]:
            u.set_password(form.cleaned_data["password"])
        u.save()
        profil, _ = Profil.objects.get_or_create(user=u)
        profil.role = form.cleaned_data["role"]
        profil.save()
        messages.success(request, "Utilisateur modifié.")
        return redirect("personnel_liste")
    return render(request, "personnel_form.html", {"form": form, "titre": f"Modifier {u.username}"})


@login_required
@role_requis("gerant")
def personnel_supprimer(request, pk):
    u = get_object_or_404(User, pk=pk)
    if request.method == "POST":
        u.delete()
        messages.success(request, "Utilisateur supprimé.")
        return redirect("personnel_liste")
    return render(request, "confirmer.html", {"objet": u, "retour": "personnel_liste"})
