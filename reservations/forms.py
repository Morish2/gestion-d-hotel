from django import forms
from .models import Reservation


class ReservationForm(forms.ModelForm):
    class Meta:
        model = Reservation
        fields = ["client", "chambre", "date_arrivee", "date_depart", "statut"]
        widgets = {
            "date_arrivee": forms.DateInput(attrs={"type": "date"}),
            "date_depart": forms.DateInput(attrs={"type": "date"}),
        }

    def clean(self):
        data = super().clean()
        chambre = data.get("chambre")
        arrivee = data.get("date_arrivee")
        depart = data.get("date_depart")
        statut = data.get("statut")
        if arrivee and depart and depart <= arrivee:
            raise forms.ValidationError("La date de départ doit être après la date d'arrivée.")
        if chambre and arrivee and depart and statut in ("en_attente", "confirmee", "en_cours"):
            qs = Reservation.objects.filter(
                chambre=chambre,
                statut__in=["en_attente", "confirmee", "en_cours"],
                date_arrivee__lt=depart,
                date_depart__gt=arrivee,
            )
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise forms.ValidationError("Cette chambre est déjà réservée sur ces dates.")
        return data
