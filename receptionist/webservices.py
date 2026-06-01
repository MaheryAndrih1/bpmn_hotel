"""
Web Services REST API pour le système hôtel
3 services principaux basés sur le BPMN:
1. ReservationService - Gestion réservations et factures
2. MenageService - Gestion ménage et stock
3. ComptabiliteService - Statistiques et rapports
"""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.utils import timezone
from datetime import datetime, timedelta
from django.db.models import Sum
from decimal import Decimal

from .models import (
    Client, Chambre, CategoriesChambre, Article, Stock,
    Reservation, Facture, Menage, MenuRestaurant,
    CommandeRestaurant, CommandeMenu
)
from .serializers import (
    ClientSerializer, ChambreSerializer, ReservationSerializer,
    FactureSerializer, MenageSerializer, MenuRestaurantSerializer,
    CommandeRestaurantSerializer, StockSerializer, StatistiquesSerializer,
    ReservationDetailSerializer, ChambreDetailSerializer
)


# ============================================================================
# SERVICE 1: RESERVATION SERVICE
# ============================================================================

class ReservationViewSet(viewsets.ModelViewSet):
    """
    Web Service 1: Gestion des Réservations
    
    Endpoints:
    - GET /api/reservations/ - Lister les réservations
    - POST /api/reservations/ - Créer une réservation
    - GET /api/reservations/{id}/ - Détail réservation + facture
    - PUT /api/reservations/{id}/ - Modifier réservation
    - DELETE /api/reservations/{id}/ - Annuler réservation
    - POST /api/reservations/{id}/confirmer/ - Confirmer réservation
    - POST /api/reservations/{id}/enregistrer/ - Enregistrer client
    - GET /api/reservations/chambres-disponibles/ - Chambres libres
    """
    
    queryset = Reservation.objects.all().order_by('-date_creation')
    serializer_class = ReservationSerializer
    permission_classes = [AllowAny]
    
    def get_serializer_class(self):
        """Serializer détaillé pour retrieve"""
        if self.action == 'retrieve':
            return ReservationDetailSerializer
        return ReservationSerializer
    
    def perform_create(self, serializer):
        """Créer réservation et générer facture"""
        reservation = serializer.save()
        
        # Générer facture automatiquement
        montant_chambre = (
            reservation.chambre.categorie.tarif_par_nuit * 
            reservation.nombre_nuits
        )
        numero_facture = f"FAC-{reservation.id}-{datetime.now().strftime('%Y%m%d')}"
        
        facture, created = Facture.objects.get_or_create(
            reservation=reservation,
            defaults={
                'numero': numero_facture,
                'montant_chambre': montant_chambre,
                'montant_total': montant_chambre,
                'montant_restaurant': 0
            }
        )
        
        # Mettre la chambre à OCCUPEE
        reservation.chambre.statut = 'OCCUPEE'
        reservation.chambre.save()
    
    @action(detail=True, methods=['post'])
    def confirmer(self, request, pk=None):
        """Confirmer une réservation"""
        reservation = self.get_object()
        reservation.statut = 'CONFIRMEE'
        reservation.save()
        return Response({
            'status': 'Réservation confirmée',
            'reservation': ReservationDetailSerializer(reservation).data
        })
    
    @action(detail=True, methods=['post'])
    def enregistrer(self, request, pk=None):
        """Enregistrer l'arrivée du client"""
        reservation = self.get_object()
        reservation.statut = 'ENREGISTREE'
        reservation.save()
        return Response({
            'status': 'Client enregistré',
            'reservation': ReservationDetailSerializer(reservation).data
        })
    
    @action(detail=False, methods=['get'])
    def chambres_disponibles(self, request):
        """Lister les chambres disponibles (PROPRE)"""
        chambres = Chambre.objects.filter(statut='PROPRE')
        serializer = ChambreSerializer(chambres, many=True)
        return Response({
            'count': chambres.count(),
            'chambres': serializer.data
        })
    
    @action(detail=True, methods=['post'])
    def payer(self, request, pk=None):
        """Payer la facture de la réservation"""
        reservation = self.get_object()
        try:
            facture = Facture.objects.get(reservation=reservation)
            facture.statut = 'PAYEE'
            facture.date_paiement = timezone.now()
            facture.save()
            
            return Response({
                'status': 'Facture payée',
                'facture': FactureSerializer(facture).data
            })
        except Facture.DoesNotExist:
            return Response(
                {'error': 'Aucune facture pour cette réservation'},
                status=status.HTTP_404_NOT_FOUND
            )


class FactureViewSet(viewsets.ModelViewSet):
    """
    Web Service 1B: Gestion des Factures
    
    Endpoints:
    - GET /api/factures/ - Lister les factures
    - GET /api/factures/{id}/ - Détail facture
    - GET /api/factures/non-payees/ - Factures non payées
    - POST /api/factures/{id}/payer/ - Payer facture
    """
    
    queryset = Facture.objects.all().order_by('-date_emission')
    serializer_class = FactureSerializer
    permission_classes = [AllowAny]
    
    @action(detail=False, methods=['get'])
    def non_payees(self, request):
        """Lister les factures non payées"""
        factures = Facture.objects.filter(statut='EMISE')
        serializer = FactureSerializer(factures, many=True)
        return Response({
            'count': factures.count(),
            'factures': serializer.data
        })
    
    @action(detail=True, methods=['post'])
    def payer(self, request, pk=None):
        """Marquer facture comme payée"""
        facture = self.get_object()
        facture.statut = 'PAYEE'
        facture.date_paiement = timezone.now()
        facture.save()
        return Response({
            'status': 'Facture payée',
            'facture': FactureSerializer(facture).data
        })


# ============================================================================
# SERVICE 2: MENAGE SERVICE
# ============================================================================

class MenageViewSet(viewsets.ModelViewSet):
    """
    Web Service 2: Gestion du Ménage et Stock
    
    Endpoints:
    - GET /api/menages/ - Lister les ménages
    - POST /api/menages/ - Enregistrer nouveau ménage
    - GET /api/menages/{id}/ - Détail ménage
    - GET /api/stock/ - Voir stock articles
    - GET /api/stock/{chambre_id}/ - Stock chambre spécifique
    - POST /api/stock/recharger/ - Recharger stock (ménage)
    """
    
    queryset = Menage.objects.all().order_by('-date_menage')
    serializer_class = MenageSerializer
    permission_classes = [AllowAny]
    
    def perform_create(self, serializer):
        """
        Créer ménage et mettre à jour stock
        Workflow:
        1. Créer enregistrement ménage
        2. Recharger stock articles (1 par article)
        3. Mettre chambre à PROPRE
        4. Notifier réceptionniste
        """
        menage = serializer.save()
        
        # Recharger stock pour chaque article
        for article in menage.articles_remis.all():
            Stock.objects.update_or_create(
                chambre=menage.chambre,
                article=article,
                defaults={'quantite': article.quantite_par_chambre}
            )
        
        # Marquer chambre comme propre
        menage.chambre.statut = 'PROPRE'
        menage.chambre.save()
        
        return menage
    
    @action(detail=False, methods=['get'])
    def par_date(self, request):
        """Lister ménages filtrés par date"""
        date_str = request.query_params.get('date', None)
        
        if date_str:
            try:
                date_obj = datetime.strptime(date_str, '%Y-%m-%d').date()
                menages = Menage.objects.filter(
                    date_menage__date=date_obj
                ).order_by('-date_menage')
            except ValueError:
                return Response(
                    {'error': 'Format date invalide (YYYY-MM-DD)'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        else:
            menages = Menage.objects.filter(
                date_menage__date=timezone.now().date()
            )
        
        serializer = MenageSerializer(menages, many=True)
        return Response({
            'count': menages.count(),
            'menages': serializer.data
        })


class StockViewSet(viewsets.ViewSet):
    """
    Web Service 2B: Gestion du Stock Articles
    
    Endpoints:
    - GET /api/stock/ - Stock global
    - GET /api/stock/chambre/{chambre_id}/ - Stock chambre
    - PUT /api/stock/{stock_id}/ - Modifier stock
    - GET /api/stock/alerte/ - Articles à renouveler
    """
    
    permission_classes = [AllowAny]
    
    def list(self, request):
        """Stock de toutes les chambres"""
        stocks = Stock.objects.all()
        serializer = StockSerializer(stocks, many=True)
        return Response({
            'count': stocks.count(),
            'stocks': serializer.data
        })
    
    @action(detail=False, methods=['get'])
    def chambre(self, request):
        """Stock d'une chambre spécifique"""
        chambre_id = request.query_params.get('chambre_id', None)
        
        if not chambre_id:
            return Response(
                {'error': 'chambre_id requis'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            chambre = Chambre.objects.get(id=chambre_id)
            stocks = Stock.objects.filter(chambre=chambre)
            serializer = StockSerializer(stocks, many=True)
            return Response({
                'chambre': ChambreSerializer(chambre).data,
                'stocks': serializer.data
            })
        except Chambre.DoesNotExist:
            return Response(
                {'error': 'Chambre non trouvée'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=False, methods=['get'])
    def alerte(self, request):
        """Articles à renouveler (quantité = 0)"""
        stocks_alerte = Stock.objects.filter(quantite=0)
        serializer = StockSerializer(stocks_alerte, many=True)
        return Response({
            'alerte_count': stocks_alerte.count(),
            'articles': serializer.data
        })
    
    @action(detail=False, methods=['get'])
    def par_categorie(self, request):
        """Stock total par catégorie de chambre"""
        resultats = {}
        
        for categorie in CategoriesChambre.objects.all():
            chambres = Chambre.objects.filter(categorie=categorie)
            stocks_par_article = {}
            
            for article in Article.objects.all():
                total = Stock.objects.filter(
                    chambre__in=chambres,
                    article=article
                ).aggregate(Sum('quantite'))['quantite__sum'] or 0
                stocks_par_article[article.get_nom_display()] = total
            
            resultats[categorie.get_nom_display()] = {
                'nombre_chambres': chambres.count(),
                'articles': stocks_par_article
            }
        
        return Response(resultats)


# ============================================================================
# SERVICE 3: COMPTABILITE SERVICE
# ============================================================================

class ComptabiliteViewSet(viewsets.ViewSet):
    """
    Web Service 3: Gestion Comptable et Statistiques
    
    Endpoints:
    - GET /api/comptabilite/statistiques/ - Statsitiques jour/période
    - GET /api/comptabilite/dashboard/ - Tableau de bord complet
    - GET /api/comptabilite/revenus/ - Revenus par jour/mois
    - GET /api/comptabilite/chambres-vendues/ - Chambres vendues
    - GET /api/comptabilite/taux-occupation/ - Taux d'occupation
    """
    
    permission_classes = [AllowAny]
    
    @action(detail=False, methods=['get'])
    def statistiques(self, request):
        """
        Statistiques jour/période
        Paramètres:
        - date_debut (YYYY-MM-DD, optional)
        - date_fin (YYYY-MM-DD, optional)
        """
        date_debut = request.query_params.get('date_debut', None)
        date_fin = request.query_params.get('date_fin', None)
        
        if not date_debut:
            date_debut = (timezone.now() - timedelta(days=30)).date()
        else:
            date_debut = datetime.strptime(date_debut, '%Y-%m-%d').date()
        
        if not date_fin:
            date_fin = timezone.now().date()
        else:
            date_fin = datetime.strptime(date_fin, '%Y-%m-%d').date()
        
        # Calcul statistiques
        factures = Facture.objects.filter(
            date_emission__date__range=[date_debut, date_fin]
        )
        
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
            'date_debut': date_debut.isoformat(),
            'date_fin': date_fin.isoformat(),
        }
        
        return Response(stats)
    
    @action(detail=False, methods=['get'])
    def dashboard(self, request):
        """Tableau de bord complet du comptable"""
        aujourd_hui = timezone.now().date()
        
        # Statistiques du jour
        factures_jour = Facture.objects.filter(
            date_emission__date=aujourd_hui
        )
        
        # Stock par catégorie
        stock_par_categorie = {}
        for categorie in CategoriesChambre.objects.all():
            chambres = Chambre.objects.filter(categorie=categorie)
            articles = {}
            for article in Article.objects.all():
                total = Stock.objects.filter(
                    chambre__in=chambres,
                    article=article
                ).aggregate(Sum('quantite'))['quantite__sum'] or 0
                articles[article.get_nom_display()] = total
            
            stock_par_categorie[categorie.get_nom_display()] = {
                'chambres_total': chambres.count(),
                'articles': articles
            }
        
        # Chambres status
        chambres_propres = Chambre.objects.filter(statut='PROPRE').count()
        chambres_occupees = Chambre.objects.filter(statut='OCCUPEE').count()
        total_chambres = Chambre.objects.count()
        
        return Response({
            'date': aujourd_hui.isoformat(),
            'statistiques': {
                'total_factures': factures_jour.count(),
                'montant_total': factures_jour.aggregate(Sum('montant_total'))['montant_total__sum'] or 0,
                'factures_payees': factures_jour.filter(statut='PAYEE').count(),
            },
            'chambres': {
                'propres': chambres_propres,
                'occupees': chambres_occupees,
                'total': total_chambres,
                'taux_occupation': f"{(chambres_occupees/total_chambres*100):.1f}%" if total_chambres > 0 else "0%"
            },
            'stock_par_categorie': stock_par_categorie,
        })
    
    @action(detail=False, methods=['get'])
    def revenus(self, request):
        """Revenus par jour ou mois"""
        periode = request.query_params.get('periode', 'jour')  # jour, semaine, mois
        
        if periode == 'jour':
            date_debut = timezone.now().date()
            date_fin = timezone.now().date()
        elif periode == 'semaine':
            date_debut = (timezone.now() - timedelta(days=7)).date()
            date_fin = timezone.now().date()
        else:  # mois
            date_debut = (timezone.now() - timedelta(days=30)).date()
            date_fin = timezone.now().date()
        
        factures = Facture.objects.filter(
            date_emission__date__range=[date_debut, date_fin]
        ).order_by('date_emission')
        
        # Grouper par jour
        revenus_par_jour = {}
        for facture in factures:
            jour = facture.date_emission.date().isoformat()
            if jour not in revenus_par_jour:
                revenus_par_jour[jour] = {
                    'montant_chambre': Decimal('0'),
                    'montant_restaurant': Decimal('0'),
                    'total': Decimal('0'),
                    'nb_factures': 0
                }
            
            revenus_par_jour[jour]['montant_chambre'] += facture.montant_chambre
            revenus_par_jour[jour]['montant_restaurant'] += facture.montant_restaurant
            revenus_par_jour[jour]['total'] += facture.montant_total
            revenus_par_jour[jour]['nb_factures'] += 1
        
        return Response({
            'periode': periode,
            'date_debut': date_debut.isoformat(),
            'date_fin': date_fin.isoformat(),
            'revenus': revenus_par_jour
        })
    
    @action(detail=False, methods=['get'])
    def chambres_vendues(self, request):
        """Chambres vendues par catégorie"""
        date_debut = request.query_params.get('date_debut', None)
        date_fin = request.query_params.get('date_fin', None)
        
        if not date_debut:
            date_debut = (timezone.now() - timedelta(days=7)).date()
        else:
            date_debut = datetime.strptime(date_debut, '%Y-%m-%d').date()
        
        if not date_fin:
            date_fin = timezone.now().date()
        else:
            date_fin = datetime.strptime(date_fin, '%Y-%m-%d').date()
        
        resultats = {}
        for categorie in CategoriesChambre.objects.all():
            chambres = Chambre.objects.filter(categorie=categorie)
            vendues = Reservation.objects.filter(
                chambre__in=chambres,
                date_creation__date__range=[date_debut, date_fin],
                statut__in=['CONFIRMEE', 'ENREGISTREE', 'COMPLETEE']
            ).count()
            
            resultats[categorie.get_nom_display()] = {
                'total': chambres.count(),
                'vendues': vendues,
                'dispo': chambres.count() - vendues,
            }
        
        return Response(resultats)
    
    @action(detail=False, methods=['get'])
    def taux_occupation(self, request):
        """Taux d'occupation global"""
        total_chambres = Chambre.objects.count()
        chambres_occupees = Chambre.objects.filter(statut='OCCUPEE').count()
        
        if total_chambres == 0:
            taux = 0
        else:
            taux = (chambres_occupees / total_chambres) * 100
        
        return Response({
            'total_chambres': total_chambres,
            'chambres_occupees': chambres_occupees,
            'chambres_libres': total_chambres - chambres_occupees,
            'taux_occupation': f"{taux:.1f}%",
            'valeur_numerique': taux
        })
