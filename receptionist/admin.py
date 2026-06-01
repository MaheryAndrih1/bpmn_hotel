from django.contrib import admin
from .models import (
    Client, CategoriesChambre, Chambre, Article, Stock,
    Reservation, Facture, Menage, MenageArticle,
    MenuRestaurant, CommandeRestaurant, CommandeMenu
)


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ('prenom', 'nom', 'email', 'telephone', 'numero_identite')
    search_fields = ('nom', 'prenom', 'email', 'numero_identite')
    list_filter = ('date_creation',)


@admin.register(CategoriesChambre)
class CategoriesChambreAdmin(admin.ModelAdmin):
    list_display = ('get_nom_display', 'tarif_par_nuit')
    list_filter = ('nom',)


@admin.register(Chambre)
class ChambreAdmin(admin.ModelAdmin):
    list_display = ('numero', 'categorie', 'statut')
    list_filter = ('statut', 'categorie')
    search_fields = ('numero',)


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ('get_nom_display', 'quantite_par_chambre')
    list_filter = ('nom',)


@admin.register(Stock)
class StockAdmin(admin.ModelAdmin):
    list_display = ('chambre', 'article', 'quantite', 'date_mise_a_jour')
    list_filter = ('article', 'date_mise_a_jour')
    search_fields = ('chambre__numero',)


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ('id', 'client', 'chambre', 'date_arrivee', 'date_depart', 'statut')
    list_filter = ('statut', 'date_arrivee', 'date_depart')
    search_fields = ('client__nom', 'client__prenom', 'chambre__numero')
    date_hierarchy = 'date_arrivee'
    readonly_fields = ('nombre_nuits', 'date_creation', 'date_modification')


@admin.register(Facture)
class FactureAdmin(admin.ModelAdmin):
    list_display = ('numero', 'reservation', 'montant_total', 'statut', 'date_emission')
    list_filter = ('statut', 'date_emission')
    search_fields = ('numero', 'reservation__id')
    date_hierarchy = 'date_emission'
    readonly_fields = ('date_emission', 'date_paiement')


class MenageArticleInline(admin.TabularInline):
    model = MenageArticle
    extra = 1


@admin.register(Menage)
class MenageAdmin(admin.ModelAdmin):
    list_display = ('chambre', 'nettoyeuse', 'date_menage')
    list_filter = ('date_menage',)
    search_fields = ('chambre__numero', 'nettoyeuse')
    date_hierarchy = 'date_menage'
    inlines = [MenageArticleInline]
    readonly_fields = ('date_menage',)


@admin.register(MenuRestaurant)
class MenuRestaurantAdmin(admin.ModelAdmin):
    list_display = ('nom', 'prix', 'actif')
    list_filter = ('actif', 'date_creation')
    search_fields = ('nom',)


class CommandeMenuInline(admin.TabularInline):
    model = CommandeMenu
    extra = 1


@admin.register(CommandeRestaurant)
class CommandeRestaurantAdmin(admin.ModelAdmin):
    list_display = ('id', 'client', 'montant_total', 'statut', 'date_commande')
    list_filter = ('statut', 'date_commande')
    search_fields = ('client__nom', 'client__prenom', 'id')
    date_hierarchy = 'date_commande'
    inlines = [CommandeMenuInline]
    readonly_fields = ('date_commande', 'date_livraison')
