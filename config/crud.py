from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django import forms
from chambres.models import Chambre
from clients.models import Client
from reservations.models import Reservation
from facturation.models import Facture
from comptes.models import Utilisateur


MODELES = {
    'chambres': {
        'modele': Chambre,
        'titre': 'Chambres',
        'colonnes': ['Numéro', 'Type', 'Capacité', 'Prix/nuit', 'Étage', 'Statut'],
        'champs': ['numero', 'type', 'capacite', 'prix_nuit', 'etage', 'statut'],
        'valeurs': lambda o: [o.numero, o.type, o.capacite, o.prix_nuit, o.etage, o.get_statut_display()],
    },
    'clients': {
        'modele': Client,
        'titre': 'Clients',
        'colonnes': ['Nom', 'Prénom', 'Téléphone', 'Email', 'Pièce', 'Nationalité'],
        'champs': ['nom', 'prenom', 'telephone', 'email', 'piece_identite', 'nationalite'],
        'valeurs': lambda o: [o.nom, o.prenom, o.telephone, o.email, o.piece_identite, o.nationalite],
    },
    'facturation': {
        'modele': Facture,
        'titre': 'Factures',
        'colonnes': ['N°', 'Client', 'Montant', 'Statut'],
        'champs': ['reservation', 'montant', 'statut'],
        'valeurs': lambda o: [o.id, o.reservation.client, o.montant, o.get_statut_display()],
    },
    'comptes': {
        'modele': Utilisateur,
        'titre': 'Personnel',
        'colonnes': ['Nom d\'utilisateur', 'Rôle', 'Actif'],
        'champs': ['username', 'role', 'is_active'],
        'valeurs': lambda o: [o.username, o.get_role_display(), o.is_active],
    },
}


def _form_pour(modele, champs):
    class Formulaire(forms.ModelForm):
        class Meta:
            model = modele
            fields = champs
    return Formulaire


@login_required
def liste(request, modele):
    config = MODELES.get(modele)
    if not config:
        messages.error(request, "Modèle inconnu.")
        return redirect('accueil')

    # Restriction : personnel réservé au gérant
    if modele == 'comptes' and getattr(request.user, 'role', None) != 'gerant':
        messages.error(request, "Accès réservé au gérant.")
        return redirect('accueil')

    Modele = config['modele']
    Formulaire = _form_pour(Modele, config['champs'])

    # Suppression
    if 'supprimer' in request.GET:
        obj = get_object_or_404(Modele, pk=request.GET['supprimer'])
        if request.method == 'POST':
            obj.delete()
            messages.success(request, "Supprimé.")
            return redirect(request.path)
        return render(request, 'confirmer.html', {'objet': obj, 'retour': request.path})

    # Création / modification
    obj = None
    if 'modifier' in request.GET:
        obj = get_object_or_404(Modele, pk=request.GET['modifier'])
    elif 'creer' in request.GET:
        obj = None
    else:
        obj = None

    if 'creer' in request.GET or 'modifier' in request.GET:
        if request.method == 'POST':
            form = Formulaire(request.POST, instance=obj)
            if form.is_valid():
                form.save()
                messages.success(request, "Enregistré.")
                return redirect(request.path)
        else:
            form = Formulaire(instance=obj)
        return render(request, 'form.html', {'titre': config['titre'], 'form': form})

    objets = [{'id': o.pk, 'valeurs': config['valeurs'](o)} for o in Modele.objects.all()]
    return render(request, 'liste.html', {
        'titre': config['titre'],
        'colonnes': config['colonnes'],
        'objets': objets,
    })
