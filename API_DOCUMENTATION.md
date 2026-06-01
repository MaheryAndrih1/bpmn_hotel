# 🌐 API REST - Documentation Complète

## 📌 Vue d'ensemble

Trois web services REST basés sur le diagramme BPMN:

1. **SERVICE RÉSERVATION** - Gestion réservations et factures
2. **SERVICE MÉNAGE** - Gestion nettoyage et stock
3. **SERVICE COMPTABILITÉ** - Statistiques et rapports

---

## 🚀 Installation & Démarrage

### 1. Installer les dépendances
```bash
pip install -r requirements.txt
```

### 2. Appliquer les migrations
```bash
python manage.py migrate
```

### 3. Lancer le serveur
```bash
python manage.py runserver
```

### 4. Accéder à la documentation
```
http://localhost:8000/api-docs/
```

---

## 🔗 SERVICE 1: RÉSERVATION

### Base URL
```
http://localhost:8000/api/reservations/
http://localhost:8000/api/factures/
```

### Endpoints Réservation

#### 1️⃣ Lister les réservations
```http
GET /api/reservations/
```

**Réponse:**
```json
{
  "count": 3,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "client": {
        "id": 1,
        "nom": "Dupont",
        "prenom": "Jean",
        "email": "jean@example.com"
      },
      "chambre": {
        "id": 1,
        "numero": "101",
        "categorie": {
          "nom": "STANDARD",
          "tarif_par_nuit": 50.00
        },
        "statut": "OCCUPEE"
      },
      "date_arrivee": "2026-06-01",
      "date_depart": "2026-06-04",
      "nombre_nuits": 3,
      "statut": "CONFIRMEE",
      "date_creation": "2026-06-01T10:00:00Z"
    }
  ]
}
```

#### 2️⃣ Créer une réservation
```http
POST /api/reservations/
Content-Type: application/json

{
  "client_id": 1,
  "chambre_id": 101,
  "date_arrivee": "2026-06-01",
  "date_depart": "2026-06-04"
}
```

**Réponse (201 Created):**
```json
{
  "id": 2,
  "client_id": 1,
  "chambre_id": 101,
  "date_arrivee": "2026-06-01",
  "date_depart": "2026-06-04",
  "nombre_nuits": 3,
  "statut": "EN_ATTENTE"
}
```

#### 3️⃣ Détail réservation (avec facture)
```http
GET /api/reservations/1/
```

**Réponse:**
```json
{
  "id": 1,
  "client": {
    "id": 1,
    "nom": "Dupont",
    "prenom": "Jean"
  },
  "chambre": {
    "numero": "101",
    "categorie": "STANDARD"
  },
  "facture": {
    "numero": "FAC-1-20260601",
    "montant_chambre": 150.00,
    "montant_restaurant": 0.00,
    "montant_total": 150.00,
    "statut": "EMISE"
  }
}
```

#### 4️⃣ Confirmer réservation
```http
POST /api/reservations/1/confirmer/
```

**Réponse:**
```json
{
  "status": "Réservation confirmée",
  "reservation": {...}
}
```

#### 5️⃣ Enregistrer client (arrivée)
```http
POST /api/reservations/1/enregistrer/
```

#### 6️⃣ Payer la facture
```http
POST /api/reservations/1/payer/
```

**Réponse:**
```json
{
  "status": "Facture payée",
  "facture": {
    "numero": "FAC-1-20260601",
    "statut": "PAYEE",
    "date_paiement": "2026-06-01T14:30:00Z"
  }
}
```

#### 7️⃣ Lister chambres disponibles
```http
GET /api/reservations/chambres-disponibles/
```

**Réponse:**
```json
{
  "count": 8,
  "chambres": [
    {
      "numero": "102",
      "categorie": "STANDARD",
      "statut": "PROPRE"
    },
    {
      "numero": "103",
      "categorie": "STANDARD",
      "statut": "PROPRE"
    }
  ]
}
```

### Endpoints Factures

#### 1️⃣ Lister les factures
```http
GET /api/factures/
```

#### 2️⃣ Factures non payées
```http
GET /api/factures/non-payees/
```

#### 3️⃣ Détail facture
```http
GET /api/factures/1/
```

#### 4️⃣ Payer une facture
```http
POST /api/factures/1/payer/
```

---

## 🧹 SERVICE 2: MÉNAGE & STOCK

### Base URL
```
http://localhost:8000/api/menages/
http://localhost:8000/api/stock/
```

### Endpoints Ménage

#### 1️⃣ Enregistrer opération ménage
```http
POST /api/menages/
Content-Type: application/json

{
  "chambre": 1,
  "nettoyeuse": "Marie Dupont",
  "article_ids": [1, 2, 3, 4],
  "notes": "Nettoyage complet"
}
```

**Réponse (201 Created):**
```json
{
  "id": 1,
  "chambre": {
    "numero": "101",
    "statut": "PROPRE"
  },
  "articles_remis": [
    {"nom": "GEL_DOUCHE"},
    {"nom": "PAPIER_HYGIENIQUE"},
    {"nom": "PANTOUFLE"},
    {"nom": "BROCHE_DENT"}
  ],
  "date_menage": "2026-06-01T15:00:00Z"
}
```

#### 2️⃣ Lister ménages du jour
```http
GET /api/menages/
```

#### 3️⃣ Ménages par date
```http
GET /api/menages/par-date/?date=2026-06-01
```

### Endpoints Stock

#### 1️⃣ Stock global
```http
GET /api/stock/
```

**Réponse:**
```json
{
  "count": 72,
  "stocks": [
    {
      "id": 1,
      "chambre": {"numero": "101"},
      "article": {"nom": "GEL_DOUCHE"},
      "quantite": 1,
      "date_mise_a_jour": "2026-06-01T15:00:00Z"
    }
  ]
}
```

#### 2️⃣ Stock chambre spécifique
```http
GET /api/stock/chambre/?chambre_id=1
```

#### 3️⃣ Articles à renouveler (quantité = 0)
```http
GET /api/stock/alerte/
```

**Réponse:**
```json
{
  "alerte_count": 12,
  "articles": [
    {
      "chambre": "101",
      "article": "GEL_DOUCHE",
      "quantite": 0
    }
  ]
}
```

#### 4️⃣ Stock par catégorie
```http
GET /api/stock/par-categorie/
```

**Réponse:**
```json
{
  "Standard": {
    "nombre_chambres": 10,
    "articles": {
      "Gel Douche": 8,
      "Papier Hygiénique": 10,
      "Pantoufles": 7,
      "Broches Dents": 10
    }
  },
  "Senior": {
    "nombre_chambres": 5,
    "articles": {
      "Gel Douche": 5,
      "Papier Hygiénique": 5,
      "Pantoufles": 4,
      "Broches Dents": 5
    }
  }
}
```

---

## 📊 SERVICE 3: COMPTABILITÉ

### Base URL
```
http://localhost:8000/api/comptabilite/
```

### Endpoints Comptabilité

#### 1️⃣ Statistiques (jour/période)
```http
GET /api/comptabilite/statistiques/
GET /api/comptabilite/statistiques/?date_debut=2026-05-01&date_fin=2026-06-01
```

**Réponse:**
```json
{
  "total_factures": 25,
  "montant_total": 3750.00,
  "montant_chambre": 3000.00,
  "montant_restaurant": 750.00,
  "factures_payees": 23,
  "chambres_vendues": 20,
  "date_debut": "2026-05-01",
  "date_fin": "2026-06-01"
}
```

#### 2️⃣ Tableau de bord complet
```http
GET /api/comptabilite/dashboard/
```

**Réponse:**
```json
{
  "date": "2026-06-01",
  "statistiques": {
    "total_factures": 5,
    "montant_total": 750.00,
    "factures_payees": 4
  },
  "chambres": {
    "propres": 8,
    "occupees": 7,
    "total": 18,
    "taux_occupation": "38.9%"
  },
  "stock_par_categorie": {
    "Standard": {
      "chambres_total": 10,
      "articles": {
        "Gel Douche": 8,
        "Papier Hygiénique": 10,
        "Pantoufles": 7,
        "Broches Dents": 10
      }
    }
  }
}
```

#### 3️⃣ Revenus par période
```http
GET /api/comptabilite/revenus/?periode=jour
GET /api/comptabilite/revenus/?periode=semaine
GET /api/comptabilite/revenus/?periode=mois
```

**Réponse:**
```json
{
  "periode": "jour",
  "date_debut": "2026-06-01",
  "date_fin": "2026-06-01",
  "revenus": {
    "2026-06-01": {
      "montant_chambre": 500.00,
      "montant_restaurant": 150.00,
      "total": 650.00,
      "nb_factures": 5
    }
  }
}
```

#### 4️⃣ Chambres vendues par catégorie
```http
GET /api/comptabilite/chambres-vendues/
GET /api/comptabilite/chambres-vendues/?date_debut=2026-05-01&date_fin=2026-06-01
```

**Réponse:**
```json
{
  "Standard": {
    "total": 10,
    "vendues": 7,
    "dispo": 3
  },
  "Senior": {
    "total": 5,
    "vendues": 4,
    "dispo": 1
  },
  "Prestige": {
    "total": 3,
    "vendues": 2,
    "dispo": 1
  }
}
```

#### 5️⃣ Taux d'occupation
```http
GET /api/comptabilite/taux-occupation/
```

**Réponse:**
```json
{
  "total_chambres": 18,
  "chambres_occupees": 7,
  "chambres_libres": 11,
  "taux_occupation": "38.9%",
  "valeur_numerique": 38.89
}
```

---

## 📋 EXEMPLES CURL

### Créer réservation
```bash
curl -X POST http://localhost:8000/api/reservations/ \
  -H "Content-Type: application/json" \
  -d '{
    "client_id": 1,
    "chambre_id": 101,
    "date_arrivee": "2026-06-01",
    "date_depart": "2026-06-04"
  }'
```

### Confirmer réservation
```bash
curl -X POST http://localhost:8000/api/reservations/1/confirmer/
```

### Enregistrer ménage
```bash
curl -X POST http://localhost:8000/api/menages/ \
  -H "Content-Type: application/json" \
  -d '{
    "chambre": 1,
    "nettoyeuse": "Marie",
    "article_ids": [1, 2, 3, 4],
    "notes": "Nettoyage complet"
  }'
```

### Voir statistiques
```bash
curl http://localhost:8000/api/comptabilite/statistiques/
```

### Voir tableau de bord
```bash
curl http://localhost:8000/api/comptabilite/dashboard/
```

---

## 🔐 Authentification

Actuellement: `AllowAny` (pas d'authentification)

Pour ajouter l'authentification (optional):

```python
# In settings.py
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.TokenAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ]
}
```

---

## 📊 Codes HTTP Utilisés

| Code | Signification |
|------|---|
| 200 | OK - Requête réussie |
| 201 | Created - Ressource créée |
| 400 | Bad Request - Erreur dans les paramètres |
| 404 | Not Found - Ressource non trouvée |
| 500 | Server Error - Erreur serveur |

---

## 🧪 Tests API avec Postman

1. Importer la collection (à créer: `hotel_api.postman_collection.json`)
2. Configurer l'environnement avec `http://localhost:8000`
3. Exécuter les requêtes dans l'ordre

---

## 📞 Workflow Complet via API

### 1. Créer client
```bash
# Via admin pour l'instant (pas de POST /api/clients/)
```

### 2. Créer réservation
```bash
curl -X POST /api/reservations/ -d {...}
```

### 3. Confirmer réservation
```bash
curl -X POST /api/reservations/1/confirmer/
```

### 4. Enregistrer client
```bash
curl -X POST /api/reservations/1/enregistrer/
```

### 5. Payer facture
```bash
curl -X POST /api/reservations/1/payer/
```

### 6. Enregistrer ménage
```bash
curl -X POST /api/menages/ -d {...}
```

### 7. Voir statistiques
```bash
curl /api/comptabilite/statistiques/
```

---

## 🎓 Intégration Frontend

### React/Vue.js
```javascript
// Lister réservations
fetch('http://localhost:8000/api/reservations/')
  .then(r => r.json())
  .then(data => console.log(data))

// Créer réservation
fetch('http://localhost:8000/api/reservations/', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    client_id: 1,
    chambre_id: 101,
    date_arrivee: '2026-06-01',
    date_depart: '2026-06-04'
  })
})
```

---

**Bon développement API! 🚀**
