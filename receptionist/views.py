from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, UpdateView
from django.urls import reverse_lazy
from django.utils import timezone
from datetime import datetime, timedelta
from django.db.models import Sum, F
from .models import (
    Reservation, Facture, Chambre, Client, Stock, Article,
    MenuRestaurant, CommandeRestaurant, Menage, CategoriesChambre
)
from .forms import ReservationForm, FactureForm, CommandeRestaurantForm, MenageForm

# ============================================================================
# VUE D'ACCUEIL
# ============================================================================

def index(request):
    """Page d'accueil du système"""
    context = {
        'reservations_actives': Reservation.objects.filter(
            statut__in=['CONFIRMEE', 'ENREGISTREE']
        ).count(),
        'chambres_disponibles': Chambre.objects.filter(statut='PROPRE').count(),
        'total_chambres': Chambre.objects.count(),
        'factures_non_payees': Facture.objects.filter(statut='EMISE').count(),
    }
    return render(request, 'receptionist/index.html', context)


# ============================================================================
# GESTION DES RESERVATIONS
# ============================================================================

class ReservationListView(ListView):
    """Liste des réservations"""
    model = Reservation
    template_name = 'receptionist/reservation_list.html'
    context_object_name = 'reservations'
    paginate_by = 20


class ReservationDetailView(DetailView):
    """Détail d'une réservation"""
    model = Reservation
    template_name = 'receptionist/reservation_detail.html'
    context_object_name = 'reservation'


class ReservationCreateView(CreateView):
    """Créer une réservation"""
    model = Reservation
    form_class = ReservationForm
    template_name = 'receptionist/reservation_form.html'
    success_url = reverse_lazy('reservation_list')
    
    def form_valid(self, form):
        response = super().form_valid(form)
        # Changer le statut de la chambre à OCCUPEE
        self.object.chambre.statut = 'OCCUPEE'
        self.object.chambre.save()
        # Créer la facture
        montant_chambre = (
            self.object.chambre.categorie.tarif_par_nuit * 
            self.object.nombre_nuits
        )
        numero_facture = f"FAC-{self.object.id}-{datetime.now().strftime('%Y%m%d')}"
        Facture.objects.create(
            numero=numero_facture,
            reservation=self.object,
            montant_chambre=montant_chambre,
            montant_total=montant_chambre,
            montant_restaurant=0
        )
        return response


# ============================================================================
# GESTION DES CHAMBRES
# ============================================================================

class ChambreListView(ListView):
    """Liste des chambres"""
    model = Chambre
    template_name = 'receptionist/chambre_list.html'
    context_object_name = 'chambres'
    paginate_by = 20


class ChambreDetailView(DetailView):
    """Détail d'une chambre et son stock"""
    model = Chambre
    template_name = 'receptionist/chambre_detail.html'
    context_object_name = 'chambre'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['stock'] = Stock.objects.filter(chambre=self.object)
        return context


# ============================================================================
# GESTION DES FACTURES
# ============================================================================

class FactureListView(ListView):
    """Liste des factures"""
    model = Facture
    template_name = 'receptionist/facture_list.html'
    context_object_name = 'factures'
    paginate_by = 20


class FactureDetailView(DetailView):
    """Détail d'une facture"""
    model = Facture
    template_name = 'receptionist/facture_detail.html'
    context_object_name = 'facture'


def facture_payer(request, pk):
    """Marquer une facture comme payée"""
    facture = get_object_or_404(Facture, pk=pk)
    if request.method == 'POST':
        facture.statut = 'PAYEE'
        facture.date_paiement = timezone.now()
        facture.save()
        return redirect('facture_detail', pk=facture.pk)
    return render(request, 'receptionist/facture_confirm_paiement.html', {'facture': facture})


# ============================================================================
# GESTION DU MENAGE
# ============================================================================

def menage_creer(request):
    """Créer une opération de ménage"""
    if request.method == 'POST':
        form = MenageForm(request.POST)
        if form.is_valid():
            menage = form.save(commit=False)
            menage.save()
            
            # Mettre à jour le stock
            for article in form.cleaned_data['articles_remis']:
                Stock.objects.update_or_create(
                    chambre=menage.chambre,
                    article=article,
                    defaults={'quantite': article.quantite_par_chambre}
                )
            
            # Mettre à jour le statut de la chambre
            menage.chambre.statut = 'PROPRE'
            menage.chambre.save()
            
            return redirect('chambre_detail', pk=menage.chambre.pk)
    else:
        form = MenageForm()
    
    return render(request, 'receptionist/menage_form.html', {'form': form})


# ============================================================================
# GESTION DU RESTAURANT
# ============================================================================

class MenuRestaurantListView(ListView):
    """Liste des menus du restaurant"""
    model = MenuRestaurant
    template_name = 'receptionist/menu_list.html'
    context_object_name = 'menus'
    
    def get_queryset(self):
        return MenuRestaurant.objects.filter(actif=True)


class CommandeRestaurantCreateView(CreateView):
    """Créer une commande restaurant"""
    model = CommandeRestaurant
    form_class = CommandeRestaurantForm
    template_name = 'receptionist/commande_form.html'
    success_url = reverse_lazy('commande_list')


class CommandeRestaurantListView(ListView):
    """Liste des commandes restaurant"""
    model = CommandeRestaurant
    template_name = 'receptionist/commande_list.html'
    context_object_name = 'commandes'
    paginate_by = 20


# ============================================================================
# TABLEAU DE BORD (COMPTABLE)
# ============================================================================

def tableau_bord(request):
    """Tableau de bord du comptable"""
    date_debut = request.GET.get('date_debut', None)
    date_fin = request.GET.get('date_fin', None)
    
    if not date_debut:
        date_debut = (timezone.now() - timedelta(days=30)).date()
    if not date_fin:
        date_fin = timezone.now().date()
    
    # Factures du jour
    factures = Facture.objects.filter(
        date_emission__date__range=[date_debut, date_fin]
    )
    
    # Statistiques
    stats = {
        'total_factures': factures.count(),
        'montant_total': factures.aggregate(Sum('montant_total'))['montant_total__sum'] or 0,
        'montant_chambre': factures.aggregate(Sum('montant_chambre'))['montant_chambre__sum'] or 0,
        'montant_restaurant': factures.aggregate(Sum('montant_restaurant'))['montant_restaurant__sum'] or 0,
        'factures_payees': factures.filter(statut='PAYEE').count(),
        'chambres_vendues': Reservation.objects.filter(
            date_creation__date__range=[date_debut, date_fin],
            statut__in=['CONFIRMEE', 'ENREGISTREE', 'COMPLETEE']
        ).count(),
    }
    
    # Stock par catégorie
    stock_par_categorie = {}
    for categorie in CategoriesChambre.objects.all():
        chambres = Chambre.objects.filter(categorie=categorie)
        articles_requis = {}
        for article in Article.objects.all():
            total_stock = Stock.objects.filter(
                chambre__in=chambres,
                article=article
            ).aggregate(Sum('quantite'))['quantite__sum'] or 0
            articles_requis[article.get_nom_display()] = total_stock
        
        stock_par_categorie[categorie.get_nom_display()] = {
            'nombre_chambres': chambres.count(),
            'articles': articles_requis
        }
    
    context = {
        'stats': stats,
        'stock_par_categorie': stock_par_categorie,
        'date_debut': date_debut,
        'date_fin': date_fin,
        'factures': factures,
    }
    
    return render(request, 'receptionist/tableau_bord.html', context)
