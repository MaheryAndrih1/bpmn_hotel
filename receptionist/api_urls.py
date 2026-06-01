"""
URLs pour l'API REST
Routes pour les 3 web services
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .webservices import (
    ReservationViewSet, FactureViewSet, MenageViewSet,
    StockViewSet, ComptabiliteViewSet
)

# Router automatique pour ViewSets
router = DefaultRouter()
router.register(r'reservations', ReservationViewSet, basename='api-reservation')
router.register(r'factures', FactureViewSet, basename='api-facture')
router.register(r'menages', MenageViewSet, basename='api-menage')
router.register(r'comptabilite', ComptabiliteViewSet, basename='api-comptabilite')

# ViewSets sans récupération d'ID
app_name = 'api'

urlpatterns = [
    path('', include(router.urls)),
    # Stock endpoints séparé (ViewSet personnalisé)
    path('stock/', StockViewSet.as_view({'get': 'list'}), name='api-stock-list'),
    path('stock/chambre/', StockViewSet.as_view({'get': 'chambre'}), name='api-stock-chambre'),
    path('stock/alerte/', StockViewSet.as_view({'get': 'alerte'}), name='api-stock-alerte'),
    path('stock/par-categorie/', StockViewSet.as_view({'get': 'par_categorie'}), name='api-stock-categorie'),
]
