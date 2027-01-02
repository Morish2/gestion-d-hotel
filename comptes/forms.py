from django import forms
from django.contrib.auth.models import User
from .models import Profil


class PersonnelForm(forms.Form):
    username = forms.CharField(max_length=150)
    first_name = forms.CharField(max_length=150, required=False)
    last_name = forms.CharField(max_length=150, required=False)
    email = forms.EmailField(required=False)
    role = forms.ChoiceField(choices=Profil.ROLES)
    password = forms.CharField(widget=forms.PasswordInput, required=False,
                               help_text="Laisser vide pour ne pas changer le mot de passe.")

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        if user:
            self.fields["username"].initial = user.username
            self.fields["first_name"].initial = user.first_name
            self.fields["last_name"].initial = user.last_name
            self.fields["email"].initial = user.email
            self.fields["role"].initial = user.profil.role

    def clean_username(self):
        username = self.cleaned_data["username"]
        qs = User.objects.filter(username=username)
        if self.user:
            qs = qs.exclude(pk=self.user.pk)
        if qs.exists():
            raise forms.ValidationError("Ce nom d'utilisateur existe déjà.")
        return username

    def clean_password(self):
        pwd = self.cleaned_data.get("password")
        if not self.user and not pwd:
            raise forms.ValidationError("Mot de passe obligatoire pour un nouvel utilisateur.")
        return pwd
