from django.contrib import admin
from .models import Reservation

# Consultation seulement : la création passe par les règles de l'application
@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ("id", "client", "chambre", "date_arrivee", "date_depart", "statut")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
