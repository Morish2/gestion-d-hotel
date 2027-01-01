from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models, transaction
from django.utils import timezone
from chambres.models import Chambre

class Reservation(models.Model):
    class Statut(models.TextChoices):
        CONFIRMEE = "confirmee", "Confirmée"
        EN_COURS = "en_cours", "En cours"
        TERMINEE = "terminee", "Terminée"
        ANNULEE = "annulee", "Annulée"
        NON_PRESENTEE = "non_presentee", "Non présentée"

    ACTIFS = [Statut.CONFIRMEE, Statut.EN_COURS]

    client = models.ForeignKey("clients.Client", on_delete=models.PROTECT)
    chambre = models.ForeignKey(Chambre, on_delete=models.PROTECT)
    date_arrivee = models.DateField("arrivée")
    date_depart = models.DateField("départ")
    date_checkin = models.DateTimeField(null=True, blank=True)
    date_checkout = models.DateTimeField(null=True, blank=True)
    date_annulation = models.DateField(null=True, blank=True, editable=False)
    nb_personnes = models.PositiveIntegerField("personnes", default=1)
    prix_nuit = models.PositiveIntegerField(editable=False)
    statut = models.CharField(max_length=15, choices=Statut.choices, default=Statut.CONFIRMEE)
    cree_par = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, editable=False)

    def __str__(self):
        return f"N°{self.pk} - {self.client}"

    def clean(self):
        a, d = self.date_arrivee, self.date_depart
        if not (a and d and self.chambre_id and self.client_id):
            return
        if d <= a:
            raise ValidationError("Le départ doit être après l’arrivée.")
        if self.chambre.etat == Chambre.Etat.MAINTENANCE:
            raise ValidationError("Cette chambre est en maintenance.")
        if not self.nb_personnes or self.nb_personnes > self.chambre.type.capacite:
            raise ValidationError("Nombre de personnes invalide pour cette chambre.")
        if not self.chambre.actif or not self.client.actif:
            raise ValidationError("Chambre ou client désactivé.")
        conflit = Reservation.objects.filter(
            chambre=self.chambre, statut__in=self.ACTIFS,
            date_arrivee__lt=d, date_depart__gt=a).exclude(pk=self.pk)
        if conflit.exists():
            raise ValidationError("La chambre est déjà réservée sur ces dates.")

    @transaction.atomic
    def enregistrer(self):
        Chambre.objects.select_for_update().get(pk=self.chambre_id)
        if self.prix_nuit is None:
            self.prix_nuit = self.chambre.type.prix_nuit
        self.clean()
        self.save()

    @property
    def nuits(self):
        fin = self.date_depart
        if self.date_checkout:
            fin = timezone.localdate(self.date_checkout)
        return max((fin - self.date_arrivee).days, 1)

    @property
    def total(self):
        extras = sum(c.quantite * c.prix_unitaire for c in self.consommation_set.all())
        return self.nuits * self.prix_nuit + extras

    @property
    def solde(self):
        return self.total - self.paye

    @property
    def paye(self):
        return sum(p.montant if p.type == "encaissement" else -p.montant for p in self.paiement_set.all())

    @property
    def a_rembourser(self):
        if self.statut == self.Statut.ANNULEE:
            ok = self.date_annulation and (self.date_arrivee - self.date_annulation).days >= 2
            return max(self.paye, 0) if ok else 0
        if self.statut == self.Statut.NON_PRESENTEE:
            return 0
        if self.statut == self.Statut.CONFIRMEE:
            return max(self.paye - self.total, 0)
        return max(-self.solde, 0)

    @transaction.atomic
    def checkin(self):
        chambre = Chambre.objects.select_for_update().get(pk=self.chambre_id)
        if self.statut != self.Statut.CONFIRMEE or timezone.localdate() < self.date_arrivee:
            raise ValidationError("Check-in impossible : statut ou date d’arrivée.")
        if chambre.etat != Chambre.Etat.DISPONIBLE:
            raise ValidationError("La chambre n’est pas disponible.")
        chambre.etat = Chambre.Etat.OCCUPEE
        chambre.save()
        self.statut, self.date_checkin = self.Statut.EN_COURS, timezone.now()
        self.save()

    @transaction.atomic
    def checkout(self, forcer=False):
        from facturation.models import Facture
        if self.statut != self.Statut.EN_COURS:
            raise ValidationError("Le client n’est pas arrivé.")
        self.date_checkout = timezone.now()
        if self.solde > 0 and not forcer:
            self.date_checkout = None
            raise ValidationError("Solde impayé : encaissez avant le départ.")
        self.statut = self.Statut.TERMINEE
        self.save()
        Chambre.objects.filter(pk=self.chambre_id).update(etat=Chambre.Etat.NETTOYAGE)
        Facture.objects.create(numero=f"F{self.pk:06d}", reservation=self, montant_total=self.total)

    def ajouter_consommation(self, service, quantite):
        if self.statut != self.Statut.EN_COURS:
            raise ValidationError("Une consommation exige une réservation en cours.")
        c = self.consommation_set.model(reservation=self, service=service, quantite=quantite, prix_unitaire=service.prix)
        c.full_clean()
        c.save()

    def payer(self, type, montant, mode):
        from facturation.models import Paiement
        p = Paiement(reservation=self, type=type, montant=montant, mode=mode)
        p.full_clean()
        if type == "remboursement" and p.montant > self.a_rembourser:
            raise ValidationError(f"Remboursement maximal : {self.a_rembourser} FCFA.")
        if type == "encaissement" and (self.statut in ("annulee", "non_presentee") or p.montant > self.solde):
            raise ValidationError("Le montant dépasse le solde à payer.")
        p.save()

    def annuler(self, statut=Statut.ANNULEE):
        if self.statut != self.Statut.CONFIRMEE:
            raise ValidationError("Seule une réservation confirmée peut être annulée.")
        self.statut, self.date_annulation = statut, timezone.localdate()
        self.save()
