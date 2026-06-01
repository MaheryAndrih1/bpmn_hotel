# 🚀 DÉMARRAGE RAPIDE - Système Gestion Hôtel

## 1️⃣ Installation des dépendances

```bash
python -m venv venv
source venv/Scripts/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## 2️⃣ Initialisation de la base de données

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

## 3️⃣ Chargement des données initiales

```bash
python setup_initial.py
```

Cela crée automatiquement:
- 3 catégories (Standard, Senior, Prestige)
- 4 articles (Gel douche, Papier, Pantoufles, Broches)
- 18 chambres (101-110, 201-205, 301-303)

## 4️⃣ Lancement du serveur

```bash
python manage.py runserver
```

## 5️⃣ Accès à l'application

- **Admin:** http://localhost:8000/admin/
  - Connexion avec votre superutilisateur
  - Créer clients, menus, factures, etc.

- **Accueil:** http://localhost:8000/
  - Voir les statistiques
  - Accéder aux réservations, chambres, factures

- **Tableau de bord:** http://localhost:8000/tableau-bord/
  - Vue comptable avec stocks et statistiques

---

## 🎯 Cas d'usage rapide

### Créer une réservation

1. Accéder à http://localhost:8000/reservations/
2. Cliquer sur "➕ Nouvelle Réservation"
3. Remplir le formulaire:
   - Client (créer d'abord un client dans l'admin si besoin)
   - Chambre (ex: 101)
   - Dates d'arrivée et départ
4. Soumettre
5. Une facture est créée automatiquement!

### Enregistrer un ménage

1. Accéder à http://localhost:8000/menage/create/
2. Sélectionner la chambre
3. Entrer le nom de la nettoyeuse
4. Cocher les articles remis
5. Soumettre
6. Le stock est automatiquement rechargé!

### Voir le tableau de bord comptable

1. Accéder à http://localhost:8000/tableau-bord/
2. Filtrer par date (optionnel)
3. Voir:
   - Statistiques du jour (factures, montants)
   - Stock par catégorie
   - Liste des factures détaillées

---

## 📁 Structure fichiers

```
bpmn_hotel/
├── manage.py
├── hotel/                  # Configuration Django
├── receptionist/           # Application principale
│   ├── models.py          # 11 modèles de données
│   ├── views.py           # Vues et logique métier
│   ├── urls.py            # Routage
│   ├── forms.py           # Formulaires
│   ├── admin.py           # Interface admin
│
├── templates/              # Templates HTML
│   ├── base.html          # Gabarit principal
│   └── receptionist/       # Templates de l'app
│
├── workflow.bpmn          # Diagramme BPMN 2.0 complet
├── requirements.txt       # Dépendances Python
├── setup_initial.py       # Script initialisation
└── README.md              # Documentation complète
```

---

## 🔐 Accès Admin

L'interface d'administration Django vous permet de:
- Créer/modifier/supprimer clients
- Créer/modifier menus restaurant
- Voir tous les modèles
- Filtrer et chercher facilement

http://localhost:8000/admin/

---

## ✅ Checklist premier démarrage

- [ ] Installer Python 3.8+
- [ ] Créer environnement virtuel
- [ ] Installer dépendances (requirements.txt)
- [ ] Exécuter migrations
- [ ] Créer superutilisateur
- [ ] Exécuter setup_initial.py
- [ ] Lancer serveur
- [ ] Accéder à http://localhost:8000/admin/
- [ ] Créer un client test
- [ ] Créer une réservation test
- [ ] Consulter le tableau de bord

---

## 🛠️ Commandes Utiles

```bash
# Accéder au shell Django
python manage.py shell

# Voir toutes les URLs disponibles
python manage.py show_urls

# Exécuter les tests (quand il y en a)
python manage.py test

# Créer migration après modifying models.py
python manage.py makemigrations

# Appliquer migrations
python manage.py migrate

# Vider la base de données (attention!)
python manage.py flush
```

---

## 📊 Visualiser le diagramme BPMN

Le fichier `workflow.bpmn` peut être ouvert avec:
- **Camunda Modeler** (gratuit): https://camunda.com/download/modeler/
- **bpmn.io**: https://bpmn.io/ (en ligne, drag&drop)

---

## 🎓 Pour comprendre le workflow

1. Lire le README.md principal pour la documentation complète
2. Consulter workflow.bpmn avec Camunda Modeler
3. Explorer les modèles dans `receptionist/models.py`
4. Tester l'interface web et admin

---

## 💡 Prochaines étapes

- [ ] Ajouter des menus restaurant dans l'admin
- [ ] Créer plusieurs clients de test
- [ ] Tester le workflow complet réservation-ménage
- [ ] Générer des statistiques sur le tableau de bord
- [ ] Personnaliser les templates HTML
- [ ] Ajouter des règles de validation métier

---

**Bon développement! 🎉**
