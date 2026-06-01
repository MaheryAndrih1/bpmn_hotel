from django.db import models
from django.utils import timezone

# ============================================================================
# MODELES POUR LE SYSTEME HOTELIER
# ============================================================================

class Client(models.Model):
    """Modèle pour les clients de l'hôtel"""
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    telephone = models.CharField(max_length=15)
    adresse = models.CharField(max_length=255, blank=True)
    numero_identite = models.CharField(max_length=50, unique=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Client"
        verbose_name_plural = "Clients"
        ordering = ['-date_creation']
    
    def __str__(self):
        return f"{self.prenom} {self.nom}"


class CategoriesChambre(models.Model):
    """Modèle pour les catégories de chambres"""
    NOM_CHOICES = [
        ('STANDARD', 'Standard'),
        ('SENIOR', 'Suite Senior'),
        ('PRESTIGE', 'Suite Prestige'),
    ]
    
    nom = models.CharField(max_length=20, choices=NOM_CHOICES, unique=True)
    description = models.TextField(blank=True)
    tarif_par_nuit = models.DecimalField(max_digits=10, decimal_places=2)
    
    class Meta:
        verbose_name = "Catégorie de Chambre"
        verbose_name_plural = "Catégories de Chambres"
    
    def __str__(self):
        return f"{self.get_nom_display()} - {self.tarif_par_nuit}€"


class Chambre(models.Model):
    """Modèle pour les chambres de l'hôtel"""
    STATUT_CHOICES = [
        ('PROPRE', 'Propre'),
        ('OCCUPEE', 'Occupée'),
        ('EN_MENAGE', 'En Ménage'),
        ('SALE', 'Sale'),
    ]
    
    numero = models.CharField(max_length=10, unique=True)
    categorie = models.ForeignKey(CategoriesChambre, on_delete=models.PROTECT)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='PROPRE')
    date_creation = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Chambre"
        verbose_name_plural = "Chambres"
        ordering = ['numero']
    
    def __str__(self):
        return f"Chambre {self.numero} ({self.categorie.get_nom_display()}) - {self.get_statut_display()}"


class Article(models.Model):
    """Modèle pour les articles d'une chambre"""
    NOM_CHOICES = [
        ('GEL_DOUCHE', 'Gel Douche'),
        ('PAPIER_HYGIENIQUE', 'Papier Hygiénique'),
        ('PANTOUFLE', 'Pantoufle'),
        ('BROCHE_DENT', 'Broches à Dents'),
    ]
    
    nom = models.CharField(max_length=50, choices=NOM_CHOICES, unique=True)
    description = models.TextField(blank=True)
    quantite_par_chambre = models.PositiveIntegerField(default=1)
    
    class Meta:
        verbose_name = "Article"
        verbose_name_plural = "Articles"
    
    def __str__(self):
        return self.get_nom_display()


class Stock(models.Model):
    """Modèle pour tracker le stock des articles"""
    chambre = models.ForeignKey(Chambre, on_delete=models.CASCADE)
    article = models.ForeignKey(Article, on_delete=models.CASCADE)
    quantite = models.PositiveIntegerField(default=0)
    date_mise_a_jour = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ('chambre', 'article')
        verbose_name = "Stock"
        verbose_name_plural = "Stocks"
    
    def __str__(self):
        return f"{self.article} - Chambre {self.chambre.numero} (x{self.quantite})"


class Reservation(models.Model):
    """Modèle pour les réservations"""
    STATUT_CHOICES = [
        ('EN_ATTENTE', 'En Attente'),
        ('CONFIRMEE', 'Confirmée'),
        ('ENREGISTREE', 'Enregistrée'),
        ('COMPLETEE', 'Complétée'),
        ('ANNULEE', 'Annulée'),
    ]
    
    client = models.ForeignKey(Client, on_delete=models.CASCADE)
    chambre = models.ForeignKey(Chambre, on_delete=models.PROTECT)
    date_arrivee = models.DateField()
    date_depart = models.DateField()
    nombre_nuits = models.PositiveIntegerField(editable=False)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='EN_ATTENTE')
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Réservation"
        verbose_name_plural = "Réservations"
        ordering = ['-date_creation']
    
    def save(self, *args, **kwargs):
        self.nombre_nuits = (self.date_depart - self.date_arrivee).days
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"Réservation {self.id} - {self.client} ({self.date_arrivee} à {self.date_depart})"


class Facture(models.Model):
    """Modèle pour les factures"""
    STATUT_CHOICES = [
        ('EMISE', 'Émise'),
        ('PAYEE', 'Payée'),
        ('REMBOURSEE', 'Remboursée'),
    ]
    
    numero = models.CharField(max_length=50, unique=True)
    reservation = models.OneToOneField(Reservation, on_delete=models.CASCADE)
    montant_total = models.DecimalField(max_digits=10, decimal_places=2)
    montant_restaurant = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    montant_chambre = models.DecimalField(max_digits=10, decimal_places=2)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='EMISE')
    date_emission = models.DateTimeField(auto_now_add=True)
    date_paiement = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = "Facture"
        verbose_name_plural = "Factures"
        ordering = ['-date_emission']
    
    def __str__(self):
        return f"Facture {self.numero} - {self.montant_total}€"


class Menage(models.Model):
    """Modèle pour tracker les opérations de ménage"""
    chambre = models.ForeignKey(Chambre, on_delete=models.CASCADE)
    date_menage = models.DateTimeField(auto_now_add=True)
    nettoyeuse = models.CharField(max_length=100)
    articles_remis = models.ManyToManyField(Article, through='MenageArticle')
    notes = models.TextField(blank=True)
    
    class Meta:
        verbose_name = "Ménage"
        verbose_name_plural = "Ménages"
        ordering = ['-date_menage']
    
    def __str__(self):
        return f"Ménage Chambre {self.chambre.numero} - {self.date_menage.strftime('%d/%m/%Y %H:%M')}"


class MenageArticle(models.Model):
    """Modèle pour tracker les articles remis lors du ménage"""
    menage = models.ForeignKey(Menage, on_delete=models.CASCADE)
    article = models.ForeignKey(Article, on_delete=models.CASCADE)
    quantite_remise = models.PositiveIntegerField(default=1)
    
    class Meta:
        unique_together = ('menage', 'article')
    
    def __str__(self):
        return f"{self.article} x{self.quantite_remise} - {self.menage}"


class MenuRestaurant(models.Model):
    """Modèle pour les menus du restaurant"""
    nom = models.CharField(max_length=100)
    description = models.TextField()
    prix = models.DecimalField(max_digits=10, decimal_places=2)
    date_creation = models.DateTimeField(auto_now_add=True)
    actif = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = "Menu Restaurant"
        verbose_name_plural = "Menus Restaurant"
        ordering = ['nom']
    
    def __str__(self):
        return f"{self.nom} - {self.prix}€"


class CommandeRestaurant(models.Model):
    """Modèle pour les commandes du restaurant"""
    STATUT_CHOICES = [
        ('EN_ATTENTE', 'En Attente'),
        ('EN_PREPARATION', 'En Préparation'),
        ('PRETE', 'Prête'),
        ('LIVREE', 'Livrée'),
        ('ANNULEE', 'Annulée'),
    ]
    
    reservation = models.ForeignKey(Reservation, on_delete=models.CASCADE, null=True, blank=True)
    client = models.ForeignKey(Client, on_delete=models.CASCADE, null=True, blank=True)
    menus = models.ManyToManyField(MenuRestaurant, through='CommandeMenu')
    montant_total = models.DecimalField(max_digits=10, decimal_places=2)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='EN_ATTENTE')
    date_commande = models.DateTimeField(auto_now_add=True)
    date_livraison = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = "Commande Restaurant"
        verbose_name_plural = "Commandes Restaurant"
        ordering = ['-date_commande']
    
    def __str__(self):
        return f"Commande #{self.id} - {self.montant_total}€"


class CommandeMenu(models.Model):
    """Modèle pour tracker les menus commandés"""
    commande = models.ForeignKey(CommandeRestaurant, on_delete=models.CASCADE)
    menu = models.ForeignKey(MenuRestaurant, on_delete=models.CASCADE)
    quantite = models.PositiveIntegerField(default=1)
    prix_unitaire = models.DecimalField(max_digits=10, decimal_places=2)
    
    class Meta:
        unique_together = ('commande', 'menu')
    
    def __str__(self):
        return f"{self.menu.nom} x{self.quantite}"
