from django.contrib import admin
from .models import Chambre, TypeChambre

admin.site.register(TypeChambre)

@admin.register(Chambre)
class ChambreAdmin(admin.ModelAdmin):
    list_display = ("numero", "type", "etage", "etat")
    list_filter = ("type", "etat")
    list_editable = ("etat",)
