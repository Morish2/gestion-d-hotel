from django import forms
from config.crud import StyleForm
from .models import Reservation

DATE = forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")

class ReservationForm(StyleForm):
    class Meta:
        model = Reservation
        fields = ["client", "chambre", "date_arrivee", "date_depart", "nb_personnes"]
        widgets = {"date_arrivee": DATE, "date_depart": DATE}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.statut == "en_cours":
            for nom in ("client", "chambre", "date_arrivee", "nb_personnes"):
                self.fields[nom].disabled = True

    def _post_clean(self):
        chambre = self.cleaned_data.get("chambre")
        if chambre and self.instance.prix_nuit is None:
            self.instance.prix_nuit = chambre.type.prix_nuit
        super()._post_clean()
