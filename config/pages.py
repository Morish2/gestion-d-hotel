from django import forms
from django.contrib.auth.password_validation import validate_password
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from chambres.models import Chambre, TypeChambre
from clients.models import Client
from comptes.models import Utilisateur
from facturation.models import Service
from .acces import acces
from .crud import StyleForm, crud

class TypeForm(StyleForm):
    class Meta:
        model = TypeChambre
        fields = ["nom", "capacite", "prix_nuit", "description", "actif"]

class ChambreForm(StyleForm):
    class Meta:
        model = Chambre
        fields = ["numero", "type", "etage", "etat", "actif"]

    def clean_etat(self):
        etat, avant = self.cleaned_data["etat"], self.initial.get("etat")
        if "occupee" in (etat, avant) and etat != avant:
            raise forms.ValidationError("L’occupation se gère par le check-in et le check-out.")
        if etat == "maintenance" and self.instance.pk and self.instance.reservation_set.filter(statut__in=["confirmee", "en_cours"]).exists():
            raise forms.ValidationError("Déplacez ou annulez d’abord les réservations de cette chambre.")
        return etat

class ClientForm(StyleForm):
    class Meta:
        model = Client
        fields = ["nom", "prenom", "telephone", "email", "numero_piece", "adresse", "actif"]

class ServiceForm(StyleForm):
    class Meta:
        model = Service
        fields = ["nom", "prix", "actif"]

class PersonnelForm(StyleForm):
    mot_de_passe = forms.CharField(widget=forms.PasswordInput, required=False, help_text="Laisser vide pour ne pas le changer.")

    class Meta:
        model = Utilisateur
        fields = ["username", "first_name", "last_name", "telephone", "role", "is_active"]

    def clean_mot_de_passe(self):
        mdp = self.cleaned_data["mot_de_passe"]
        if mdp:
            validate_password(mdp)
        elif not self.instance.pk:
            raise forms.ValidationError("Mot de passe obligatoire.")
        return mdp

    def save(self, commit=True):
        u = super().save(commit=False)
        if self.cleaned_data["mot_de_passe"]:
            u.set_password(self.cleaned_data["mot_de_passe"])
        u.save()
        return u

@acces()
def fiche_client(request, pk):
    client = get_object_or_404(Client, pk=pk)
    return render(request, "client.html", {"c": client, "reservations": client.reservation_set.order_by("-date_arrivee")})

@require_POST
@acces()
def nettoyee(request, pk):
    Chambre.objects.filter(pk=pk, etat="nettoyage").update(etat="disponible")
    return redirect("chambre_liste")

urls = (
    crud("chambres/types", "type", "Types de chambres", TypeForm, [("Nom", "nom"), ("Capacité", "capacite"), ("Prix/nuit", "prix_nuit"), ("Actif", "actif")], admin_liste=True)
    + crud("chambres", "chambre", "Chambres", ChambreForm, [("Numéro", "numero"), ("Type", "type"), ("Étage", "etage"), ("État", "etat"), ("Active", "actif")], filtres=("type", "etat"))
    + crud("clients", "client", "Clients", ClientForm, [("Nom", "nom"), ("Prénom", "prenom"), ("Téléphone", "telephone"), ("Actif", "actif")], admin_edit=False, recherche=("nom", "prenom", "telephone"), fiche=fiche_client)
    + crud("factures/services", "service", "Services", ServiceForm, [("Nom", "nom"), ("Prix", "prix"), ("Actif", "actif")], admin_liste=True)
    + crud("personnel", "personnel", "Personnel", PersonnelForm, [("Identifiant", "username"), ("Rôle", "role"), ("Actif", "is_active")], admin_liste=True)
)
