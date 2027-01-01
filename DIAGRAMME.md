# Diagramme de la base de données

```mermaid
erDiagram
    TypeChambre ||--o{ Chambre : classe
    Client ||--o{ Reservation : fait
    Utilisateur |o--o| Client : compte
    Utilisateur ||--o{ Reservation : cree
    Chambre ||--o{ Reservation : concerne
    Reservation ||--o{ Consommation : contient
    Service ||--o{ Consommation : designe
    Reservation ||--o{ Paiement : recoit
    Reservation ||--o| Facture : produit
```
