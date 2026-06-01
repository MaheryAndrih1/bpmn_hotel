"""
DOCUMENTATION TECHNIQUE - Modèles de Données

Ce fichier décrit en détail la structure de la base de données
et les relations entre les modèles.
"""

# ============================================================================
# 1. CLIENT
# ============================================================================
"""
Représente un client de l'hôtel

Champs:
- id (PK, auto)
- nom (CharField, 100)
- prenom (CharField, 100)
- email (EmailField, unique)
- telephone (CharField, 15)
- adresse (CharField, 255, nullable)
- numero_identite (CharField, 50, unique) ← Pièce d'identité requise
- date_creation (DateTimeField, auto_now_add)

Relations:
- Reservation (1-N): Un client peut avoir plusieurs réservations
- CommandeRestaurant (1-N): Un client peut faire plusieurs commandes

Exemple:
    client = Client.objects.create(
        nom="Dupont",
        prenom="Jean",
        email="jean@example.com",
        numero_identite="123456789"
    )
"""

# ============================================================================
# 2. CATEGORIESCHAMBRE
# ============================================================================
"""
Les 3 types de chambres disponibles

Champs:
- id (PK, auto)
- nom (CharField, 20, choices=['STANDARD', 'SENIOR', 'PRESTIGE'], unique)
- description (TextField)
- tarif_par_nuit (DecimalField, 10,2)

Choix disponibles:
- STANDARD → Suite Junior (50€/nuit)
- SENIOR → Suite Confort (80€/nuit)
- PRESTIGE → Suite Luxe (120€/nuit)

Relations:
- Chambre (1-N): Une catégorie a plusieurs chambres

Exemple:
    cat_standard = CategoriesChambre.objects.create(
        nom='STANDARD',
        tarif_par_nuit=50.00
    )
"""

# ============================================================================
# 3. CHAMBRE
# ============================================================================
"""
Une chambre physique de l'hôtel

Champs:
- id (PK, auto)
- numero (CharField, 10, unique) - Ex: "101", "2A", "301"
- categorie (FK → CategoriesChambre) - Catégorie de chambre
- statut (CharField, 20, choices=[...]) - État actuel
- date_creation (DateTimeField, auto_now_add)

Statuts possibles:
- PROPRE ✅ - Chambre propre et disponible pour réservation
- OCCUPEE 🏃 - Client actuellement dans la chambre
- EN_MENAGE 🧹 - En cours de nettoyage
- SALE ⚠️ - Nécessite nettoyage

Relations:
- CategoriesChambre (FK): Quelle catégorie
- Stock (1-N): Articles disponibles dans la chambre
- Reservation (1-N): Historique des réservations
- Menage (1-N): Historique des ménages

Exemple:
    chambre = Chambre.objects.create(
        numero="101",
        categorie=cat_standard,
        statut='PROPRE'
    )
"""

# ============================================================================
# 4. ARTICLE
# ============================================================================
"""
Les 4 articles fournis dans chaque chambre

Champs:
- id (PK, auto)
- nom (CharField, 50, choices=[...], unique)
- description (TextField)
- quantite_par_chambre (PositiveIntegerField, default=1)

Articles requis:
- GEL_DOUCHE → Gel Douche (1 par chambre)
- PAPIER_HYGIENIQUE → Papier Hygiénique (1 par chambre)
- PANTOUFLE → Pantoufles (1 par chambre)
- BROCHE_DENT → Broches à Dents (1 par chambre)

Relations:
- Stock (1-N): Stock par chambre
- Menage (N-N via MenageArticle): Articles remis lors nettoyage

Workflow articles:
1. Client réserve → Stock à 1 (avant arrivée)
2. Client occupe nuit 1 → Stock à 0 (consommé)
3. Client occupe nuit 2 → Stock reste à 0
4. Client quitte → Ménage remplace → Stock à 1 à nouveau
"""

# ============================================================================
# 5. STOCK
# ============================================================================
"""
Gestion du stock des articles par chambre

Champs:
- id (PK, auto)
- chambre (FK → Chambre)
- article (FK → Article)
- quantite (PositiveIntegerField)
- date_mise_a_jour (DateTimeField, auto_now)

Constraint:
- unique_together: (chambre, article) - Une seule ligne par chambre+article

Exemple:
    Stock.objects.create(
        chambre=chambre_101,
        article=gel_douche,
        quantite=1  # 1 gel douche à jour 1
    )

Évolution du stock:
- Jour 1: Arrivée → Quantité = 1
- Jour 1: Nuit → Quantité consommée → Quantité = 0
- Jour 2: Nuit → Quantité reste 0
- Jour 3: Départ → Ménage → Quantité remise à 1
"""

# ============================================================================
# 6. RESERVATION
# ============================================================================
"""
Représente une réservation d'une chambre

Champs:
- id (PK, auto)
- client (FK → Client)
- chambre (FK → Chambre) - Protected (pas de suppression si réservation)
- date_arrivee (DateField)
- date_depart (DateField)
- nombre_nuits (PositiveIntegerField, editable=False) - Auto-calculé
- statut (CharField, 20, choices=[...])
- date_creation (DateTimeField, auto_now_add)
- date_modification (DateTimeField, auto_now)

Statuts possibles:
- EN_ATTENTE ⏳ - Réservation en attente de confirmation
- CONFIRMEE ✓ - Réservation confirmée
- ENREGISTREE 📝 - Client enregistré
- COMPLETEE ✅ - Réservation finalisée
- ANNULEE ❌ - Réservation annulée

Workflow réservation:
1. Client réserve → EN_ATTENTE
2. Facture émise et payée → CONFIRMEE
3. Client se présente → ENREGISTREE
4. Client quitte et ménage complet → COMPLETEE

Exemple:
    reservation = Reservation.objects.create(
        client=client,
        chambre=chambre_101,
        date_arrivee=date(2026, 6, 1),
        date_depart=date(2026, 6, 4)
    )
    # nombre_nuits calculé automatiquement: 3
"""

# ============================================================================
# 7. FACTURE
# ============================================================================
"""
Document de facturation pour une réservation

Champs:
- id (PK, auto)
- numero (CharField, 50, unique) - Format: "FAC-001-20260601"
- reservation (OneToOneField → Reservation)
- montant_chambre (DecimalField, 10,2)
- montant_restaurant (DecimalField, 10,2, default=0)
- montant_total (DecimalField, 10,2) - Calculé
- statut (CharField, 20, choices=[...])
- date_emission (DateTimeField, auto_now_add)
- date_paiement (DateTimeField, nullable)

Statuts possibles:
- EMISE 📄 - Facture émise, non payée
- PAYEE ✅ - Facture payée
- REMBOURSEE 💰 - Montant remboursé

Calcul montant:
- montant_chambre = categorie.tarif_par_nuit × nombre_nuits
- montant_restaurant = Somme des commandes si client a chambre
- montant_total = montant_chambre + montant_restaurant

Exemple:
    # Réservation Standard 3 nuits = 50€ × 3 = 150€
    # 1 commande restaurant = 50€
    # Total = 200€
    facture = Facture.objects.create(
        numero="FAC-001-20260601",
        reservation=reservation,
        montant_chambre=150.00,
        montant_restaurant=50.00
        # montant_total calculé: 200.00
    )
"""

# ============================================================================
# 8. MENAGE
# ============================================================================
"""
Enregistrement d'une opération de nettoyage

Champs:
- id (PK, auto)
- chambre (FK → Chambre)
- date_menage (DateTimeField, auto_now_add)
- nettoyeuse (CharField, 100) - Nom personne qui nettoie
- articles_remis (ManyToMany → Article via MenageArticle)
- notes (TextField, nullable)

Relations:
- MenageArticle (1-N): Détail des articles remis

Workflow ménage:
1. Client quitte → Chambre = "SALE"
2. Nettoyeuse crée "Menage" → Select articles
3. Stock rechargé (quantité = 1 par article)
4. Chambre = "PROPRE" → Disponible pour réservation
5. Réceptionniste notifiée

Exemple:
    menage = Menage.objects.create(
        chambre=chambre_101,
        nettoyeuse="Marie Dupont",
        notes="Ménage complet - Normal"
    )
    # Ajouter les articles
    menage.articles_remis.set([gel, papier, pantoufles, broches])
    # Stock automatiquement rechargé pour tous
"""

# ============================================================================
# 9. MENAGEARTICLE
# ============================================================================
"""
Détail des articles remis lors d'une opération de ménage

Champs:
- id (PK, auto)
- menage (FK → Menage)
- article (FK → Article)
- quantite_remise (PositiveIntegerField, default=1)

Constraint:
- unique_together: (menage, article)

Exemple:
    MenageArticle.objects.create(
        menage=menage,
        article=gel_douche,
        quantite_remise=1
    )
"""

# ============================================================================
# 10. MENURESTAURANT
# ============================================================================
"""
Un plat/menu du restaurant

Champs:
- id (PK, auto)
- nom (CharField, 100)
- description (TextField)
- prix (DecimalField, 10,2)
- date_creation (DateTimeField, auto_now_add)
- actif (BooleanField, default=True) - Disponible?

Relations:
- CommandeMenu (1-N): Menus commandés

Exemple:
    menu = MenuRestaurant.objects.create(
        nom="Steak Frites",
        description="Steak 200g + Frites maison",
        prix=25.00
    )
"""

# ============================================================================
# 11. COMMODERESTAURANT
# ============================================================================
"""
Une commande au restaurant

Champs:
- id (PK, auto)
- reservation (FK → Reservation, nullable) - Si client a chambre
- client (FK → Client, nullable) - Si pas de chambre
- menus (ManyToMany → MenuRestaurant via CommandeMenu)
- montant_total (DecimalField, 10,2)
- statut (CharField, 20, choices=[...])
- date_commande (DateTimeField, auto_now_add)
- date_livraison (DateTimeField, nullable)

Statuts possibles:
- EN_ATTENTE ⏳ - Commande enregistrée
- EN_PREPARATION 👨‍🍳 - En cours de préparation
- PRETE ✓ - Prête à être servie
- LIVREE 🚚 - Servie au client
- ANNULEE ❌ - Commande annulée

Workflow commande:
1. Client commande → EN_ATTENTE
2. Restaurant commence → EN_PREPARATION
3. Plats prêts → PRETE
4. Client reçoit → LIVREE
5. Si client a chambre → Facture additionnée

Exemple:
    commande = CommandeRestaurant.objects.create(
        reservation=reservation,  # Client avec chambre
        montant_total=50.00
    )
"""

# ============================================================================
# 12. COMMANDEMENU
# ============================================================================
"""
Détail: un menu commandé

Champs:
- id (PK, auto)
- commande (FK → CommandeRestaurant)
- menu (FK → MenuRestaurant)
- quantite (PositiveIntegerField, default=1)
- prix_unitaire (DecimalField, 10,2)

Constraint:
- unique_together: (commande, menu)

Exemple:
    CommandeMenu.objects.create(
        commande=commande,
        menu=steak_frites,
        quantite=2,
        prix_unitaire=25.00
    )
"""

# ============================================================================
# DIAGRAMME DE RELATIONS
# ============================================================================
"""
Client
  ├─ 1:N ─> Reservation
  │           ├─ 1:1 ─> Facture
  │           └─ 1:N ─> Chambre
  │
  └─ 1:N ─> CommandeRestaurant

Chambre
  ├─ N:1 ─> CategoriesChambre
  │           └─ nom (STANDARD, SENIOR, PRESTIGE)
  │
  ├─ 1:N ─> Stock
  │           └─ N:1 ─> Article (GEL, PAPIER, PANTOUFLE, BROCHE)
  │
  ├─ 1:N ─> Menage
  │           └─ N:M ─> Article (via MenageArticle)
  │
  └─ 1:N ─> Reservation

MenuRestaurant
  └─ 1:N ─> CommandeMenu
              └─ N:1 ─> CommandeRestaurant
                         ├─ N:1 ─> Client
                         └─ N:1 ─> Reservation
"""

# ============================================================================
# WORKFLOW MÉTIER COMPLET
# ============================================================================
"""
TIMELINE D'UNE RÉSERVATION:

1. JOUR 0 - Réservation Web
   - Client réserve via site web
   - Réservation: EN_ATTENTE
   - Chambre: PROPRE

2. JOUR 0 - Facturation
   - Réceptionniste émet facture
   - Facture: EMISE
   - Client paye
   - Facture: PAYEE → Réservation: CONFIRMEE

3. JOUR J (Arrivée)
   - Client arrive et se présente
   - Réservation: ENREGISTREE
   - Chambre: OCCUPEE
   - Stock articles: 1 pour chaque article

4. JOUR J à J+2 (Nuits)
   - Client occupe chambre
   - Chaque nuit: Articles consommés
   - Stock diminue: 1 → 0
   - Réservation: ENREGISTREE

5. JOUR J+2 (Départ)
   - Client quitte la chambre
   - Chambre: OCCUPEE → SALE
   - Réservation: COMPLETEE

6. JOUR J+2 - Ménage (PARALLÈLE A)
   - Femme de ménage nettoie
   - Ménage: créé
   - Articles remis: 1 pour chaque
   - Stock: 0 → 1 pour chaque article
   - Chambre: SALE → PROPRE

6. JOUR J+2 - Comptabilité (PARALLÈLE B)
   - Comptable reçoit copie facture
   - Vérifie stock des articles
   - Compte les factures du jour
   - Génère tableau de bord
   - Rapporte: X chambres vendues vs Y articles en stock

7. FIN
   - Chambre propre et disponible pour nouveau client
   - Facture archivée
   - Cycle recommence
"""

# ============================================================================
# NOTES DE DÉVELOPPEMENT
# ============================================================================
"""
1. COHÉRENCE TRANSACTIONS:
   - Utiliser transaction.atomic() pour les opérations critiques
   - Ménage + Stock + Chambre statut doivent être synchronisés

2. PERMISSIONS:
   - Réceptionniste: Réservations + Factures
   - Ménage: Enregistrer nettoyage
   - Comptable: Tableau de bord + Stock
   - Manager: Tout

3. ALERTES STOCKS:
   - Stock à 0 = Chambre pas vendable jusqu'à ménage
   - Faire requête SELECT WHERE stock.quantite = 0

4. CALCULS FACTURES:
   - Automatique à la création réservation
   - Modifiable si restaurant additionné après
   - Vérifier transitions statut avant modification

5. RAPPORTS COMPTABLES:
   - Total montants par jour/semaine/mois
   - Chambres vendues vs disponibles
   - Stock par catégorie
   - Taux occupation
"""
