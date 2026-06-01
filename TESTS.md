"""
Tests et Validation des Modèles Django
À exécuter dans: python manage.py shell
"""

# ============================================================================
# TEST 1: Créer les catégories de chambres
# ============================================================================

def test_categories():
    from receptionist.models import CategoriesChambre
    
    # Créer catégories
    cat_standard = CategoriesChambre.objects.create(
        nom='STANDARD',
        tarif_par_nuit=50.00
    )
    cat_senior = CategoriesChambre.objects.create(
        nom='SENIOR',
        tarif_par_nuit=80.00
    )
    cat_prestige = CategoriesChambre.objects.create(
        nom='PRESTIGE',
        tarif_par_nuit=120.00
    )
    
    print("✓ Catégories créées:")
    for cat in CategoriesChambre.objects.all():
        print(f"  - {cat}")

# ============================================================================
# TEST 2: Créer les articles
# ============================================================================

def test_articles():
    from receptionist.models import Article
    
    articles_data = [
        ('GEL_DOUCHE', 'Gel Douche'),
        ('PAPIER_HYGIENIQUE', 'Papier Hygiénique'),
        ('PANTOUFLE', 'Pantoufles'),
        ('BROCHE_DENT', 'Broches à Dents'),
    ]
    
    for nom, desc in articles_data:
        Article.objects.get_or_create(
            nom=nom,
            defaults={'description': desc, 'quantite_par_chambre': 1}
        )
    
    print("✓ Articles créés:")
    for article in Article.objects.all():
        print(f"  - {article.get_nom_display()}")

# ============================================================================
# TEST 3: Créer des chambres
# ============================================================================

def test_chambres():
    from receptionist.models import Chambre, CategoriesChambre
    
    cat_standard = CategoriesChambre.objects.get(nom='STANDARD')
    
    for i in range(1, 4):
        Chambre.objects.create(
            numero=f"10{i}",
            categorie=cat_standard,
            statut='PROPRE'
        )
    
    print("✓ Chambres créées:")
    for chambre in Chambre.objects.all():
        print(f"  - {chambre}")

# ============================================================================
# TEST 4: Créer un client
# ============================================================================

def test_client():
    from receptionist.models import Client
    
    client = Client.objects.create(
        nom="Dupont",
        prenom="Jean",
        email="jean.dupont@example.com",
        telephone="+33612345678",
        numero_identite="123456789"
    )
    
    print(f"✓ Client créé: {client}")
    return client

# ============================================================================
# TEST 5: Créer une réservation
# ============================================================================

def test_reservation(client):
    from receptionist.models import Reservation, Chambre
    from datetime import date
    
    chambre = Chambre.objects.first()
    
    reservation = Reservation.objects.create(
        client=client,
        chambre=chambre,
        date_arrivee=date(2026, 6, 1),
        date_depart=date(2026, 6, 4)
    )
    
    print(f"✓ Réservation créée: {reservation}")
    print(f"  Nombre de nuits: {reservation.nombre_nuits}")
    return reservation

# ============================================================================
# TEST 6: Vérifier la facture auto-créée
# ============================================================================

def test_facture(reservation):
    from receptionist.models import Facture
    
    facture = Facture.objects.get(reservation=reservation)
    
    print(f"✓ Facture créée: {facture}")
    print(f"  Montant chambre: {facture.montant_chambre}€")
    print(f"  Montant total: {facture.montant_total}€")
    print(f"  Statut: {facture.get_statut_display()}")

# ============================================================================
# TEST 7: Créer un menu restaurant
# ============================================================================

def test_menu():
    from receptionist.models import MenuRestaurant
    
    menu = MenuRestaurant.objects.create(
        nom="Steak Frites",
        description="Steak 200g + Frites maison",
        prix=25.00
    )
    
    print(f"✓ Menu créé: {menu}")
    return menu

# ============================================================================
# TEST 8: Passer une commande restaurant
# ============================================================================

def test_commande_restaurant(client, reservation):
    from receptionist.models import CommandeRestaurant, CommandeMenu, MenuRestaurant
    
    menu = MenuRestaurant.objects.first()
    
    commande = CommandeRestaurant.objects.create(
        reservation=reservation,
        montant_total=50.00  # 2 x menu
    )
    
    CommandeMenu.objects.create(
        commande=commande,
        menu=menu,
        quantite=2,
        prix_unitaire=25.00
    )
    
    print(f"✓ Commande restaurant créée: {commande}")
    print(f"  Montant: {commande.montant_total}€")

# ============================================================================
# TEST 9: Enregistrer un ménage
# ============================================================================

def test_menage():
    from receptionist.models import Menage, Chambre, Article, Stock
    
    chambre = Chambre.objects.first()
    
    menage = Menage.objects.create(
        chambre=chambre,
        nettoyeuse="Marie Dupont"
    )
    
    # Ajouter les articles remis
    articles = Article.objects.all()
    for article in articles:
        menage.articles_remis.add(article)
        # Mettre à jour le stock
        Stock.objects.update_or_create(
            chambre=chambre,
            article=article,
            defaults={'quantite': 1}
        )
    
    # Chambre passe à PROPRE
    chambre.statut = 'PROPRE'
    chambre.save()
    
    print(f"✓ Ménage enregistré: {menage}")
    print(f"  Chambre: {menage.chambre.numero}")
    print(f"  Nettoyeuse: {menage.nettoyeuse}")
    print(f"  Articles remis: {menage.articles_remis.count()}")

# ============================================================================
# TEST 10: Compter les commandes et factures du jour
# ============================================================================

def test_statistiques():
    from receptionist.models import Facture, Reservation
    from django.utils import timezone
    from datetime import timedelta
    
    date_debut = (timezone.now() - timedelta(days=1)).date()
    date_fin = timezone.now().date()
    
    factures = Facture.objects.filter(
        date_emission__date__range=[date_debut, date_fin]
    )
    
    reservations = Reservation.objects.filter(
        date_creation__date__range=[date_debut, date_fin],
        statut__in=['CONFIRMEE', 'ENREGISTREE', 'COMPLETEE']
    )
    
    print("✓ Statistiques:")
    print(f"  Factures: {factures.count()}")
    print(f"  Montant total: {factures.aggregate(Sum=Sum('montant_total'))['Sum'] or 0}€")
    print(f"  Réservations actives: {reservations.count()}")

# ============================================================================
# EXÉCUTION DES TESTS
# ============================================================================

if __name__ == '__main__':
    print("\n" + "="*60)
    print("TESTS DES MODÈLES DJANGO")
    print("="*60 + "\n")
    
    try:
        test_categories()
        print()
        
        test_articles()
        print()
        
        test_chambres()
        print()
        
        client = test_client()
        print()
        
        reservation = test_reservation(client)
        print()
        
        test_facture(reservation)
        print()
        
        test_menu()
        print()
        
        test_commande_restaurant(client, reservation)
        print()
        
        test_menage()
        print()
        
        test_statistiques()
        print()
        
        print("="*60)
        print("✅ TOUS LES TESTS PASSÉS!")
        print("="*60 + "\n")
        
    except Exception as e:
        print(f"\n❌ ERREUR: {e}\n")
        import traceback
        traceback.print_exc()

# ============================================================================
# POUR EXÉCUTER DANS LE SHELL DJANGO:
# ============================================================================
"""
python manage.py shell

# Importer et exécuter les tests
exec(open('TESTS.md').read())

# Ou exécuter individuellement:
from receptionist.models import *

# Créer une catégorie
CategoriesChambre.objects.create(nom='STANDARD', tarif_par_nuit=50)

# Voir toutes les réservations
Reservation.objects.all()

# Filtrer les factures non payées
Facture.objects.filter(statut='EMISE')

# Compter les chambres propres
Chambre.objects.filter(statut='PROPRE').count()
"""
