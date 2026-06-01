"""
Script d'initialisation de la base de données
Crée les catégories de chambres et les articles par défaut
"""

import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hotel.settings')
django.setup()

from receptionist.models import CategoriesChambre, Article, Chambre

def setup_categories():
    """Créer les catégories de chambres"""
    print("📋 Création des catégories de chambres...")
    
    categories = [
        ('STANDARD', 'Chambre Standard', 50.00),
        ('SENIOR', 'Suite Senior - Confort', 80.00),
        ('PRESTIGE', 'Suite Prestige - Luxe', 120.00),
    ]
    
    for nom, desc, prix in categories:
        obj, created = CategoriesChambre.objects.get_or_create(
            nom=nom,
            defaults={'description': desc, 'tarif_par_nuit': prix}
        )
        status = "✓ Créée" if created else "- Existe"
        print(f"  {status}: {nom} ({prix}€/nuit)")

def setup_articles():
    """Créer les articles par défaut"""
    print("\n📦 Création des articles...")
    
    articles = [
        ('GEL_DOUCHE', 'Gel Douche', 1),
        ('PAPIER_HYGIENIQUE', 'Papier Hygiénique', 1),
        ('PANTOUFLE', 'Pantoufles', 1),
        ('BROCHE_DENT', 'Broches à Dents', 1),
    ]
    
    for nom, desc, qty in articles:
        obj, created = Article.objects.get_or_create(
            nom=nom,
            defaults={'description': desc, 'quantite_par_chambre': qty}
        )
        status = "✓ Créé" if created else "- Existe"
        print(f"  {status}: {desc} (x{qty} par chambre)")

def setup_chambres():
    """Créer des chambres de démonstration"""
    print("\n🛏️ Création des chambres...")
    
    categories = {
        'STANDARD': 10,
        'SENIOR': 5,
        'PRESTIGE': 3,
    }
    
    for nom_cat, count in categories.items():
        cat = CategoriesChambre.objects.get(nom=nom_cat)
        
        # Standard: 101-110, Senior: 201-205, Prestige: 301-303
        if nom_cat == 'STANDARD':
            start, prefix = 101, '1'
        elif nom_cat == 'SENIOR':
            start, prefix = 201, '2'
        else:
            start, prefix = 301, '3'
        
        for i in range(count):
            num = f"{prefix}{i+1:02d}"
            obj, created = Chambre.objects.get_or_create(
                numero=num,
                defaults={'categorie': cat, 'statut': 'PROPRE'}
            )
            if created:
                print(f"  ✓ Créée: Chambre {num} ({cat.get_nom_display()})")

if __name__ == '__main__':
    print("🏨 Initialisation du système Hotel...")
    setup_categories()
    setup_articles()
    setup_chambres()
    print("\n✅ Initialisation terminée!")
