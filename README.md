# Gestion d'hôtel (Django)

## Démarrer
Installer Python 3.10 ou plus, puis dans ce dossier : `python lancer.py`
Ouvrir http://127.0.0.1:8000 (Internet nécessaire la première fois, et pour le style Bootstrap).

| Compte de démonstration | Mot de passe |
|---|---|
| gerant (administrateur) | Demo-Hotel-2027 |
| reception | Demo-Hotel-2027 |

Changer ces mots de passe dans « Personnel » avant tout usage réel. Le nom de l'hôtel se règle dans `.env`.

## Tests
`venv/bin/python manage.py test` (Windows : `venv\Scripts\python manage.py test`)

## Limites
Usage local. Une mise en ligne demande un vrai serveur, DEBUG=0 et PostgreSQL.
Taxes non calculées. Les graphiques et les e-mails (bonus) ne sont pas inclus.
Clients : /inscription/, /reserver/ et /mes-reservations/. Réserver en ligne ne demande pas de paiement.
Commiter les migrations créées au premier lancement.
