from django import forms
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db.models import ProtectedError, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import path
from .acces import acces, est_admin

class StyleForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for c in self.fields.values():
            c.widget.attrs["class"] = "form-check-input" if isinstance(c.widget, forms.CheckboxInput) else "form-control"

def crud(prefixe, nom, titre, form_class, colonnes, admin_liste=False, admin_edit=True, recherche=(), filtres=(), fiche=None):
    model = form_class.Meta.model

    @acces(admin_liste)
    def liste(request):
        objets = model.objects.all().order_by("pk")
        q = request.GET.get("q", "").strip()
        if q and recherche:
            cond = Q()
            for champ in recherche:
                cond |= Q(**{champ + "__icontains": q})
            objets = objets.filter(cond)
        choix = []
        for champ in filtres:
            f = model._meta.get_field(champ)
            options = [(str(v), l) for v, l in f.get_choices(include_blank=False)]
            valeur = request.GET.get(champ, "")
            if valeur in dict(options):
                objets = objets.filter(**{champ: valeur})
            choix.append((champ, f.verbose_name, options, valeur))
        lignes = []
        for o in objets:
            cellules = []
            for _, attr in colonnes:
                affiche = getattr(o, f"get_{attr}_display", None)
                v = affiche() if affiche else getattr(o, attr)
                cellules.append({True: "Oui", False: "Non"}[v] if isinstance(v, bool) else v)
            lignes.append((o, cellules))
        return render(request, "liste_crud.html", {
            "titre": titre, "nom": nom, "entetes": [c[0] for c in colonnes], "lignes": lignes, "q": q,
            "recherche": recherche, "choix": choix, "modifiable": not admin_edit or est_admin(request.user),
            "fiche": nom + "_fiche" if fiche else "", "chambres": nom == "chambre"})

    @acces(admin_edit)
    def editer(request, pk=None):
        objet = get_object_or_404(model, pk=pk) if pk else None
        form = form_class(request.POST or None, instance=objet)
        if form.is_valid():
            form.save()
            messages.success(request, "Enregistré.")
            return redirect(nom + "_liste")
        return render(request, "form.html", {"titre": titre, "form": form, "bouton": "Enregistrer"})

    @acces(admin_edit)
    def supprimer(request, pk):
        objet = get_object_or_404(model, pk=pk)
        if request.method == "POST":
            if objet == request.user:
                messages.error(request, "Vous ne pouvez pas supprimer votre compte.")
            else:
                try:
                    objet.delete()
                    messages.success(request, "Supprimé.")
                except ProtectedError:
                    setattr(objet, "is_active" if hasattr(objet, "is_active") else "actif", False)
                    objet.save()
                    messages.warning(request, "Élément déjà utilisé : il a été désactivé.")
            return redirect(nom + "_liste")
        return render(request, "confirmer.html", {"objet": objet})

    urls = [path(f"{prefixe}/", liste, name=nom + "_liste"),
            path(f"{prefixe}/nouveau/", editer, name=nom + "_nouveau"),
            path(f"{prefixe}/<int:pk>/modifier/", editer, name=nom + "_modifier"),
            path(f"{prefixe}/<int:pk>/supprimer/", supprimer, name=nom + "_supprimer")]
    if fiche:
        urls.append(path(f"{prefixe}/<int:pk>/", fiche, name=nom + "_fiche"))
    return urls
