# Suivi d'avancement — Gestion d'hôtel (Django)

> Fichier de suivi demandé par le cahier des charges (livrable §6).

## Légende
- [x] Terminé et vérifié
- [~] En cours / partiel
- [ ] À faire

## 1. Environnement
- [x] venv Python 3.12 + Django 5.2.20 + python-dotenv
- [x] `.env` (SECRET_KEY, DEBUG)
- [x] Migrations appliquées
- [x] Tests de base (5/5 OK)

## 2. Gestion des chambres (§4.1)
- [x] Modèle Chambre (numéro, type, capacité, prix, étage, statut)
- [x] CRUD chambres (vues + templates + URLs)
- [x] Filtre par statut et par type
- [x] Vue « plan de l'hôtel » par étage

## 3. Gestion des clients (§4.2)
- [x] Modèle Client
- [x] CRUD clients réel
- [x] Historique des séjours par client

## 4. Gestion des réservations (§4.3)
- [x] Modèle Reservation + propriétés nuits/montant
- [x] Vérification automatique des disponibilités (anti double réservation)
- [x] Check-in / check-out en un clic
- [x] CRUD réservations complet

## 5. Facturation (§4.4)
- [x] Modèle Facture
- [x] Génération automatique depuis une réservation (au check-out)
- [x] Impression de la facture (window.print)
- [x] Suivi payée / impayée (bascule statut)

## 6. Personnel et rôles (§4.5)
- [x] Modèle Profil (gérant / réceptionniste)
- [x] CRUD utilisateurs avec rôle
- [x] Accès restreint selon le rôle (décorateur role_requis)

## 7. Réservation en ligne client (§4.6)
- [x] Page publique de disponibilités
- [x] Réservation en ligne fonctionnelle (sans paiement)
- [x] Espace client : voir ses réservations

## 8. Livrables (§6)
- [x] Code source
- [x] README
- [x] Comptes de démonstration (gerant / reception — Demo-Hotel-2027)
- [x] Fichier de suivi (ce fichier)

## 9. Critères d'acceptation (§7)
- [x] Toutes les fonctionnalités du point 4 opérationnelles

---

## Journal
- 2027-01-02 : lecture du cahier des charges, audit de l'existant, création du fichier de suivi.
- 2027-01-02 : implémentation CRUD chambres + filtres + plan de l'hôtel.
- 2027-01-02 : implémentation CRUD clients réel + historique des séjours.
- 2027-01-02 : anti double réservation, check-in/check-out, génération auto facture, bascule payée/impayée.
- 2027-01-02 : CRUD personnel + rôles + restrictions d'accès.
- 2027-01-02 : réservation en ligne publique + espace client.
- 2027-01-02 : `manage.py check` OK, 5 tests OK, toutes les URLs se résolvent.
