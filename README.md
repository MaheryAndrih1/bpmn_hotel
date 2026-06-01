# Système de Gestion Hôtel & Restaurant - BPMN et Django

## 📋 Vue d'ensemble

Ce projet modélise le processus métier (BPMN) d'un hôtel avec restaurant et crée une application Django pour gérer:
- **Réservations** de chambres
- **3 catégories** de chambres (Standard, Suite Senior, Suite Prestige)
- **Gestion des stocks** d'articles (gel douche, papier hygiénique, pantoufles, broches)
- **Ménage** des chambres avec renouvellement des articles
- **Facturation** et **paiements**
- **Commandes restaurant** avec facturation combinée
- **Tableau de bord comptable** pour le suivi des ventes et stocks

---

## 🏗️ Structure du Projet

```
bpmn_hotel/
├── manage.py                 # Gestionnaire Django
├── hotel/                    # Configuration Django
│   ├── __init__.py
│   ├── settings.py          # Configuration du projet
│   ├── urls.py              # URLs principales
│   └── wsgi.py              # Configuration WSGI
├── receptionist/            # Application principal
│   ├── models.py            # Modèles de données
│   ├── views.py             # Vues et logique métier
│   ├── urls.py              # URLs de l'app
│   ├── forms.py             # Formulaires
│   ├── admin.py             # Interface admin
│   └── apps.py              # Configuration app
├── templates/               # Templates HTML (à créer)
├── workflow.bpmn            # Diagramme BPMN 2.0
├── requirements.txt         # Dépendances Python
└── README.md               # Ce fichier
```

---

## 🗄️ Modèles de Données

### 1. **Client**
```
- nom, prénom, email, téléphone, adresse
- numéro_identite (unique)
- date_création
```

### 2. **CategoriesChambre**
```
- nom: STANDARD, SENIOR, PRESTIGE
- description
- tarif_par_nuit
```

### 3. **Chambre**
```
- numero (unique)
- categorie (FK)
- statut: PROPRE, OCCUPEE, EN_MENAGE, SALE
```

### 4. **Article** (fournitures chambre)
```
- nom: GEL_DOUCHE, PAPIER_HYGIENIQUE, PANTOUFLE, BROCHE_DENT
- quantite_par_chambre
```

### 5. **Stock**
```
- chambre (FK)
- article (FK)
- quantite
- unique_together: (chambre, article)
```

### 6. **Réservation**
```
- client (FK)
- chambre (FK)
- date_arrivee, date_depart
- nombre_nuits (auto-calculé)
- statut: EN_ATTENTE, CONFIRMEE, ENREGISTREE, COMPLETEE, ANNULEE
```

### 7. **Facture**
```
- numero (unique)
- reservation (OneToOne)
- montant_chambre
- montant_restaurant
- montant_total
- statut: EMISE, PAYEE, REMBOURSEE
- date_emission, date_paiement
```

### 8. **Menage**
```
- chambre (FK)
- nettoyeuse
- date_menage
- articles_remis (ManyToMany via MenageArticle)
- notes
```

### 9. **MenuRestaurant**
```
- nom
- description
- prix
- actif
```

### 10. **CommandeRestaurant**
```
- reservation (FK, nullable) - si client a une chambre
- client (FK, nullable)
- menus (ManyToMany via CommandeMenu)
- montant_total
- statut: EN_ATTENTE, EN_PREPARATION, PRETE, LIVREE, ANNULEE
```

---

## 🔄 Processus BPMN Principal

Le fichier `workflow.bpmn` contient le processus complet:

### **Phase 1: Réservation Web**
1. Client réserve via site web
2. Vérifier disponibilité
3. Sélectionner catégorie (Standard/Senior/Prestige)
4. Enregistrer identité du client
5. Réceptionniste émet facture
6. Encaisser le paiement

### **Phase 2: Décision Paiement**
- ✅ Paiement accepté → Confirmer réservation
- ❌ Paiement refusé → Annuler réservation

### **Phase 3: Occupation Chambre**
1. Client occupe la chambre
2. Consommer les 4 articles par nuit
3. Si pas dernier jour → Passer au lendemain (boucle)
4. Si dernier jour → Client quitte

### **Phase 4: Parallélisation (Ménage + Comptabilité)**

**Branche Ménage:**
1. Femme de ménage nettoie
2. Remplacer les 4 articles
3. Notifier réceptionniste (statut: PROPRE)

**Branche Comptabilité:**
1. Comptable reçoit copie facture
2. Vérifier stock des articles
3. Compter les factures du jour
4. Générer tableau de bord (chambres vendues vs stock)

### **Phase 5: Fin**
- Chambre marquée PROPRE et disponible

---

## 🍽️ Processus Restaurant BPMN

1. Client consulte menus (site/Facebook)
2. Client passe commande
3. **Décision**: Client a-t-il une réservation chambre?
   - **OUI** → Additionner avec facture chambre (même lieu de paiement)
   - **NON** → Créer facture restaurant séparée
4. Restaurant prépare
5. Restaurant sert
6. Commande complétée

---

## 🚀 Installation et Configuration

### Prérequis
- Python 3.8+
- pip

### Étapes

1. **Créer un environnement virtuel:**
```bash
python -m venv venv
source venv/Scripts/activate  # Windows: venv\Scripts\activate
```

2. **Installer les dépendances:**
```bash
pip install -r requirements.txt
```

3. **Créer les migrations:**
```bash
python manage.py makemigrations
```

4. **Appliquer les migrations:**
```bash
python manage.py migrate
```

5. **Créer un superutilisateur:**
```bash
python manage.py createsuperuser
```

6. **Lancer le serveur:**
```bash
python manage.py runserver
```

7. **Accéder à l'application:**
- Admin: `http://localhost:8000/admin/`
- Accueil: `http://localhost:8000/`

---

## 📍 URLs de l'Application

| URL | Description |
|-----|-------------|
| `/` | Page d'accueil |
| `/reservations/` | Liste des réservations |
| `/reservations/create/` | Créer une réservation |
| `/reservations/<id>/` | Détail d'une réservation |
| `/chambres/` | Liste des chambres |
| `/chambres/<id>/` | Détail d'une chambre + stock |
| `/factures/` | Liste des factures |
| `/factures/<id>/` | Détail d'une facture |
| `/factures/<id>/payer/` | Payer une facture |
| `/menage/create/` | Enregistrer ménage |
| `/menus/` | Liste des menus restaurant |
| `/commandes/` | Liste des commandes restaurant |
| `/commandes/create/` | Créer commande restaurant |
| `/tableau-bord/` | Tableau de bord comptable |

---

## 📊 Workflow Clés

### Création d'une Réservation
```
1. Créer réservation (Client + Chambre + Dates)
2. Chambre passe à "OCCUPEE"
3. Facture générée automatiquement (montant = tarif × nombre_nuits)
4. Stock articles remis à 0 jusqu'à première visite ménage
```

### Ménage et Stocks
```
1. Femme de ménage crée opération "Ménage"
2. Sélectionne articles remis (4 par défaut)
3. Chambre passe à "PROPRE"
4. Stock articles rechargé à 1 par article
5. Réceptionniste notifiée (chambre disponible pour réservation)
```

### Facturation
```
1. Facture générée à la réservation (montant chambre)
2. Si commande restaurant → ajouter montant_restaurant
3. Montant total = montant_chambre + montant_restaurant
4. Encaisser paiement → Statut = "PAYEE"
```

### Tableau de Bord Comptable
```
1. Filtrer par date (défaut: derniers 30 jours)
2. Afficher:
   - Total factures du jour/période
   - Montant total (chambre + restaurant)
   - Chambres vendues
   - Stock par catégorie et article
   - Taux de remplissage (chambres vendues/disponibles)
```

---

## 🔧 Commandes Utiles

### Créer un superutilisateur interactif:
```bash
python manage.py createsuperuser
```

### Charger des données de test:
```bash
python manage.py shell
```
Puis dans le shell:
```python
from receptionist.models import CategoriesChambre, Article, Chambre

# Créer catégories
CategoriesChambre.objects.create(nom='STANDARD', tarif_par_nuit=50)
CategoriesChambre.objects.create(nom='SENIOR', tarif_par_nuit=80)
CategoriesChambre.objects.create(nom='PRESTIGE', tarif_par_nuit=120)

# Créer articles
Article.objects.create(nom='GEL_DOUCHE', quantite_par_chambre=1)
Article.objects.create(nom='PAPIER_HYGIENIQUE', quantite_par_chambre=1)
Article.objects.create(nom='PANTOUFLE', quantite_par_chambre=1)
Article.objects.create(nom='BROCHE_DENT', quantite_par_chambre=1)

# Créer chambres
cat_standard = CategoriesChambre.objects.get(nom='STANDARD')
for i in range(1, 11):
    Chambre.objects.create(numero=f"101-{i}", categorie=cat_standard)
```

---

## 📈 Cas d'Usage Principaux

### 1️⃣ Client Réserve Chambre Standard pour 3 Nuits
```
- Sélectionne Standard (50€/nuit)
- Réservation du 01/06 au 04/06
- Facture auto: 50 × 3 = 150€
- Paye 150€ → Facture = PAYEE
- Chambre = OCCUPEE
```

### 2️⃣ Chaque Nuit: Articles Consommés
```
- Réception note consommation des 4 articles
- Stock diminue d'1 par article/nuit
- Après 3 nuits: Stock = 0 pour tous les articles
```

### 3️⃣ Client Quitte - Ménage
```
- Femme de ménage: Nettoie + remet les 4 articles
- Stock redevient: 1 pour chaque article
- Chambre = PROPRE
- Comptable: Valide compte du jour
```

### 4️⃣ Commande Restaurant
```
- Client commande 2 menus à 25€ = 50€
- A réservation chambre? OUI
- Additionner sur facture: 150€ + 50€ = 200€
- Paiement unique
```

---

## 📝 Fichiers Principaux

- **workflow.bpmn** - Diagramme BPMN 2.0 complet (ouvrir avec Camunda Modeler)
- **models.py** - 11 modèles de données complets
- **views.py** - 15+ vues générant les pages
- **forms.py** - Formulaires pour réservation, ménage, etc.
- **admin.py** - Interface d'administration complète

---

## 🎓 Notes Pédagogiques

Ce projet démontre:
- ✅ Modélisation BPMN complète avec décisions et parallélisation
- ✅ Architecture Django avec modèles relationnels complexes
- ✅ Workflow métier: réservation → occupation → ménage → comptabilité
- ✅ Gestion d'inventaire (stock articles)
- ✅ Facturation et paiements
- ✅ Processus parallèles (ménage + comptabilité simultanés)
- ✅ Tableaux de bord et reporting

---

## 📞 Support

Pour des questions ou modifications, consulter:
1. Le diagramme BPMN: `workflow.bpmn`
2. Les modèles: `receptionist/models.py`
3. Les URLs: `receptionist/urls.py`

---

**Créé pour le cours UML L3 - 2026**
