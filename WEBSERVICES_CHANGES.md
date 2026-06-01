# 🌐 WEB SERVICES REST - MODIFICATIONS APPORTÉES

## 📝 Résumé des Changements

Création de **3 web services REST API** basés sur le diagramme BPMN créé précédemment.

---

## 🔧 FICHIERS MODIFIÉS

### 1. **requirements.txt** ✏️
**Avant:**
```
Django==4.2.0
python-dateutil==2.8.2
```

**Après:**
```
Django==4.2.0
python-dateutil==2.8.2
djangorestframework==3.14.0
django-cors-headers==4.0.0
```

**Raison:** Ajouter Django REST Framework (pour l'API) et CORS (pour les requêtes cross-origin)

---

### 2. **hotel/settings.py** ✏️
**Modifications:**

#### A) INSTALLED_APPS - Ajouter les apps REST
```python
INSTALLED_APPS = [
    # ... apps Django existantes
    'rest_framework',
    'corsheaders',
    'receptionist',
]
```

#### B) MIDDLEWARE - Ajouter CORS
```python
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'corsheaders.middleware.CorsMiddleware',  # ← NOUVEAU
    'django.contrib.sessions.middleware.SessionMiddleware',
    # ... autres middleware
]
```

#### C) Ajouter configuration REST Framework et CORS (fin fichier)
```python
# REST Framework Configuration
REST_FRAMEWORK = {
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
}

# CORS Configuration
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:8000",
    "http://127.0.0.1:3000",
]
```

**Raison:** Configuration API REST et support requêtes depuis d'autres domaines

---

### 3. **hotel/urls.py** ✏️
**Avant:**
```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('receptionist.urls')),
]
```

**Après:**
```python
from django.contrib import admin
from django.urls import path, include
from rest_framework.documentation import include_docs_urls

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('receptionist.api_urls')),              # ← NOUVEAU
    path('api-docs/', include_docs_urls(title='Hotel API')),    # ← NOUVEAU
    path('', include('receptionist.urls')),
]
```

**Raison:** Router les requêtes API vers les web services

---

## 📄 FICHIERS CRÉÉS

### 1. **receptionist/serializers.py** 📝 (NOUVEAU)
**Contenu:** 
- 8 serializers pour convertir modèles Django ↔ JSON
- Sérializers simples: `ArticleSerializer`, `ClientSerializer`, etc.
- Sérializers complexes avec relations: `ReservationSerializer`, `FactureSerializer`
- Sérializer pour opérations: `StatistiquesSerializer`

**Exemple:**
```python
class ReservationSerializer(serializers.ModelSerializer):
    client = ClientSerializer(read_only=True)
    chambre = ChambreSerializer(read_only=True)
    # ... génère JSON pour réservations
```

---

### 2. **receptionist/webservices.py** 📝 (NOUVEAU)
**Contenu: 3 Web Services REST**

#### SERVICE 1: ReservationViewSet
```python
class ReservationViewSet(viewsets.ModelViewSet):
    # Endpoints:
    # GET /api/reservations/
    # POST /api/reservations/
    # GET /api/reservations/{id}/
    # POST /api/reservations/{id}/confirmer/
    # POST /api/reservations/{id}/enregistrer/
    # POST /api/reservations/{id}/payer/
    # GET /api/reservations/chambres-disponibles/
```

**Fonctionnalités:**
- ✅ Lister/créer/modifier réservations
- ✅ Générer facture automatiquement
- ✅ Confirmer réservation
- ✅ Enregistrer arrivée client
- ✅ Payer facture
- ✅ Voir chambres disponibles

#### SERVICE 2: MenageViewSet + StockViewSet
```python
class MenageViewSet(viewsets.ModelViewSet):
    # POST /api/menages/ - Enregistrer ménage
    # GET /api/menages/par-date/ - Ménages par date

class StockViewSet(viewsets.ViewSet):
    # GET /api/stock/ - Stock global
    # GET /api/stock/chambre/ - Stock chambre
    # GET /api/stock/alerte/ - Articles = 0
    # GET /api/stock/par-categorie/ - Stock par catégorie
```

**Fonctionnalités:**
- ✅ Enregistrer nettoyage
- ✅ Recharger stock automatiquement
- ✅ Voir stock articles
- ✅ Alertes stock faible
- ✅ Statistiques par catégorie

#### SERVICE 3: ComptabiliteViewSet
```python
class ComptabiliteViewSet(viewsets.ViewSet):
    # GET /api/comptabilite/statistiques/
    # GET /api/comptabilite/dashboard/
    # GET /api/comptabilite/revenus/
    # GET /api/comptabilite/chambres-vendues/
    # GET /api/comptabilite/taux-occupation/
```

**Fonctionnalités:**
- ✅ Statistiques jour/période
- ✅ Tableau de bord complet
- ✅ Revenus par jour/semaine/mois
- ✅ Chambres vendues par catégorie
- ✅ Taux d'occupation

---

### 3. **receptionist/api_urls.py** 📝 (NOUVEAU)
**Contenu:**
```python
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register(r'reservations', ReservationViewSet)
router.register(r'factures', FactureViewSet)
router.register(r'menages', MenageViewSet)
router.register(r'comptabilite', ComptabiliteViewSet)

urlpatterns = [
    path('', include(router.urls)),
    # Stock endpoints...
]
```

**Raison:** Routes automatiques pour les web services REST

---

### 4. **API_DOCUMENTATION.md** 📝 (NOUVEAU)
**Contenu:** Documentation complète API (500+ lignes)
- Vue d'ensemble des 3 services
- Installation & démarrage
- Tous les endpoints avec exemples
- Réponses JSON
- Exemples CURL
- Workflow complet
- Intégration frontend

---

## 📊 RÉSUMÉ DES MODIFICATIONS

| Fichier | Type | Changement |
|---------|------|-----------|
| requirements.txt | Modifié ✏️ | +2 packages (DRF, CORS) |
| hotel/settings.py | Modifié ✏️ | +INSTALLED_APPS, MIDDLEWARE, config |
| hotel/urls.py | Modifié ✏️ | +routes /api/, /api-docs/ |
| receptionist/serializers.py | Créé 📝 | +8 serializers (350 lignes) |
| receptionist/webservices.py | Créé 📝 | +3 web services (500+ lignes) |
| receptionist/api_urls.py | Créé 📝 | +Router et routes API |
| API_DOCUMENTATION.md | Créé 📝 | +Documentation complète |

**Total:** 3 fichiers modifiés + 4 fichiers créés

---

## 🎯 WEB SERVICES CRÉÉS

### SERVICE 1: RESERVATION
**Endpoints:** 10+
**Modèles:** Reservation, Facture, Client, Chambre
**Workflow BPMN:** Réservation web → Facturation → Paiement → Confirmation

### SERVICE 2: MENAGE & STOCK
**Endpoints:** 8+
**Modèles:** Menage, Stock, Article, Chambre
**Workflow BPMN:** Ménage → Renouvellement articles → Chambres propres

### SERVICE 3: COMPTABILITÉ
**Endpoints:** 5+
**Modèles:** Facture, Reservation, Chambre, Stock
**Workflow BPMN:** Comptabilité du jour → Statistiques → Tableau de bord

---

## 🚀 COMMENT UTILISER

### 1. Installer
```bash
pip install -r requirements.txt
```

### 2. Migrer
```bash
python manage.py migrate
```

### 3. Lancer
```bash
python manage.py runserver
```

### 4. Accéder
```
API: http://localhost:8000/api/
Docs: http://localhost:8000/api-docs/
Admin: http://localhost:8000/admin/
Web: http://localhost:8000/
```

---

## 📋 ENDPOINTS DISPONIBLES

### Réservation Service
```
GET    /api/reservations/                     - Lister
POST   /api/reservations/                     - Créer
GET    /api/reservations/{id}/                - Détail
POST   /api/reservations/{id}/confirmer/      - Confirmer
POST   /api/reservations/{id}/payer/          - Payer
GET    /api/reservations/chambres-disponibles/ - Libres
GET    /api/factures/                         - Factures
GET    /api/factures/non-payees/              - Non payées
```

### Ménage Service
```
GET    /api/menages/                          - Lister
POST   /api/menages/                          - Enregistrer
GET    /api/menages/par-date/                 - Par date
GET    /api/stock/                            - Stock global
GET    /api/stock/chambre/                    - Stock chambre
GET    /api/stock/alerte/                     - Alertes
GET    /api/stock/par-categorie/              - Par catégorie
```

### Comptabilité Service
```
GET    /api/comptabilite/statistiques/        - Stats
GET    /api/comptabilite/dashboard/           - Dashboard
GET    /api/comptabilite/revenus/             - Revenus
GET    /api/comptabilite/chambres-vendues/    - Vendues
GET    /api/comptabilite/taux-occupation/     - Taux
```

---

## 🔐 Sécurité

Actuellement: **AllowAny** (développement)

Pour activer l'authentification (production):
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

## 📊 Structure Web Services

```
WEB SERVICES (API REST)
│
├─ SERVICE 1: RESERVATION
│  ├─ ReservationViewSet (10+ actions)
│  └─ FactureViewSet (5+ actions)
│
├─ SERVICE 2: MENAGE & STOCK
│  ├─ MenageViewSet (3+ actions)
│  └─ StockViewSet (4+ actions)
│
└─ SERVICE 3: COMPTABILITÉ
   └─ ComptabiliteViewSet (5+ actions)

TOTAL: 3 ViewSets + 25+ endpoints
```

---

## 🧪 Tester

### Avec curl
```bash
# Réservations
curl http://localhost:8000/api/reservations/

# Statistiques
curl http://localhost:8000/api/comptabilite/statistiques/

# Stock
curl http://localhost:8000/api/stock/par-categorie/
```

### Avec Postman
- Import: API_DOCUMENTATION.md
- Exécuter les requêtes

### Avec Python
```python
import requests

resp = requests.get('http://localhost:8000/api/reservations/')
print(resp.json())
```

---

## 📚 Documentation

Tous les endpoints et exemples dans: **API_DOCUMENTATION.md**

---

**Web Services Prêts! 🚀**
