"""
Serializers pour l'API REST
Convertissent les modèles Django en JSON et inversement
"""

from rest_framework import serializers
from .models import (
    Client, Chambre, CategoriesChambre, Article, Stock,
    Reservation, Facture, Menage, MenuRestaurant,
    CommandeRestaurant, CommandeMenu
)


# ============================================================================
# SERIALIZERS SIMPLES
# ============================================================================

class CategoriesChambreSerializer(serializers.ModelSerializer):
    """Catégories de chambres"""
    class Meta:
        model = CategoriesChambre
        fields = ['id', 'nom', 'description', 'tarif_par_nuit']


class ArticleSerializer(serializers.ModelSerializer):
    """Articles (gel, papier, pantoufles, broches)"""
    class Meta:
        model = Article
        fields = ['id', 'nom', 'description', 'quantite_par_chambre']


class ClientSerializer(serializers.ModelSerializer):
    """Client de l'hôtel"""
    class Meta:
        model = Client
        fields = ['id', 'nom', 'prenom', 'email', 'telephone', 
                 'numero_identite', 'date_creation']
        read_only_fields = ['date_creation']


class ChambreSerializer(serializers.ModelSerializer):
    """Chambre avec catégorie"""
    categorie = CategoriesChambreSerializer(read_only=True)
    categorie_id = serializers.PrimaryKeyRelatedField(
        write_only=True,
        queryset=CategoriesChambre.objects.all(),
        source='categorie'
    )
    
    class Meta:
        model = Chambre
        fields = ['id', 'numero', 'categorie', 'categorie_id', 'statut', 'date_creation']
        read_only_fields = ['date_creation']


class StockSerializer(serializers.ModelSerializer):
    """Stock articles par chambre"""
    article = ArticleSerializer(read_only=True)
    chambre = ChambreSerializer(read_only=True)
    
    class Meta:
        model = Stock
        fields = ['id', 'chambre', 'article', 'quantite', 'date_mise_a_jour']


class MenuRestaurantSerializer(serializers.ModelSerializer):
    """Menu du restaurant"""
    class Meta:
        model = MenuRestaurant
        fields = ['id', 'nom', 'description', 'prix', 'actif', 'date_creation']


# ============================================================================
# SERIALIZERS COMPLEXES (AVEC RELATIONS)
# ============================================================================

class ReservationSerializer(serializers.ModelSerializer):
    """Réservation avec client et chambre"""
    client = ClientSerializer(read_only=True)
    chambre = ChambreSerializer(read_only=True)
    client_id = serializers.PrimaryKeyRelatedField(
        write_only=True,
        queryset=Client.objects.all(),
        source='client'
    )
    chambre_id = serializers.PrimaryKeyRelatedField(
        write_only=True,
        queryset=Chambre.objects.all(),
        source='chambre'
    )
    
    class Meta:
        model = Reservation
        fields = ['id', 'client', 'client_id', 'chambre', 'chambre_id',
                 'date_arrivee', 'date_depart', 'nombre_nuits',
                 'statut', 'date_creation', 'date_modification']
        read_only_fields = ['nombre_nuits', 'date_creation', 'date_modification']


class FactureSerializer(serializers.ModelSerializer):
    """Facture avec réservation"""
    reservation = ReservationSerializer(read_only=True)
    reservation_id = serializers.PrimaryKeyRelatedField(
        write_only=True,
        queryset=Reservation.objects.all(),
        source='reservation'
    )
    
    class Meta:
        model = Facture
        fields = ['id', 'numero', 'reservation', 'reservation_id',
                 'montant_chambre', 'montant_restaurant', 'montant_total',
                 'statut', 'date_emission', 'date_paiement']
        read_only_fields = ['numero', 'date_emission']


class CommandeMenuSerializer(serializers.ModelSerializer):
    """Menu commandé avec détails"""
    menu = MenuRestaurantSerializer(read_only=True)
    
    class Meta:
        model = CommandeMenu
        fields = ['id', 'menu', 'quantite', 'prix_unitaire']


class CommandeRestaurantSerializer(serializers.ModelSerializer):
    """Commande restaurant avec menus"""
    client = ClientSerializer(read_only=True)
    reservation = ReservationSerializer(read_only=True)
    menus = CommandeMenuSerializer(
        source='commandemenu_set',
        many=True,
        read_only=True
    )
    
    class Meta:
        model = CommandeRestaurant
        fields = ['id', 'client', 'reservation', 'menus',
                 'montant_total', 'statut', 'date_commande', 'date_livraison']
        read_only_fields = ['date_commande']


class MenageSerializer(serializers.ModelSerializer):
    """Opération de ménage"""
    chambre = ChambreSerializer(read_only=True)
    articles_remis = ArticleSerializer(many=True, read_only=True)
    article_ids = serializers.PrimaryKeyRelatedField(
        write_only=True,
        many=True,
        queryset=Article.objects.all(),
        source='articles_remis'
    )
    
    class Meta:
        model = Menage
        fields = ['id', 'chambre', 'nettoyeuse', 'articles_remis',
                 'article_ids', 'notes', 'date_menage']
        read_only_fields = ['date_menage']


# ============================================================================
# SERIALIZERS POUR OPERATIONS COMPLEXES
# ============================================================================

class ReservationDetailSerializer(serializers.ModelSerializer):
    """Réservation complète avec facture"""
    client = ClientSerializer(read_only=True)
    chambre = ChambreSerializer(read_only=True)
    facture = FactureSerializer(source='facture', read_only=True)
    
    class Meta:
        model = Reservation
        fields = ['id', 'client', 'chambre', 'date_arrivee', 'date_depart',
                 'nombre_nuits', 'statut', 'facture', 'date_creation']
        read_only_fields = ['nombre_nuits', 'facture', 'date_creation']


class ChambreDetailSerializer(serializers.ModelSerializer):
    """Chambre avec son stock"""
    categorie = CategoriesChambreSerializer(read_only=True)
    stock = serializers.SerializerMethodField()
    
    def get_stock(self, obj):
        stocks = Stock.objects.filter(chambre=obj)
        return StockSerializer(stocks, many=True).data
    
    class Meta:
        model = Chambre
        fields = ['id', 'numero', 'categorie', 'statut', 'stock', 'date_creation']


class StatistiquesSerializer(serializers.Serializer):
    """Statistiques du jour/période"""
    total_factures = serializers.IntegerField()
    montant_total = serializers.DecimalField(max_digits=10, decimal_places=2)
    montant_chambre = serializers.DecimalField(max_digits=10, decimal_places=2)
    montant_restaurant = serializers.DecimalField(max_digits=10, decimal_places=2)
    factures_payees = serializers.IntegerField()
    chambres_vendues = serializers.IntegerField()
    date_debut = serializers.DateField()
    date_fin = serializers.DateField()
