from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from facturation.models import Facture


@login_required
def detail(request, pk):
    facture = get_object_or_404(Facture, pk=pk)
    return render(request, 'facture.html', {'facture': facture})
