from django.urls import path
from . import views

urlpatterns = [
    # Accueil
    path('', views.index, name='index'),
    
    # Réservations
    path('reservations/', views.ReservationListView.as_view(), name='reservation_list'),
    path('reservations/<int:pk>/', views.ReservationDetailView.as_view(), name='reservation_detail'),
    path('reservations/create/', views.ReservationCreateView.as_view(), name='reservation_create'),
    
    # Chambres
    path('chambres/', views.ChambreListView.as_view(), name='chambre_list'),
    path('chambres/<int:pk>/', views.ChambreDetailView.as_view(), name='chambre_detail'),
    
    # Factures
    path('factures/', views.FactureListView.as_view(), name='facture_list'),
    path('factures/<int:pk>/', views.FactureDetailView.as_view(), name='facture_detail'),
    path('factures/<int:pk>/payer/', views.facture_payer, name='facture_payer'),
    
    # Ménage
    path('menage/create/', views.menage_creer, name='menage_create'),
    
    # Restaurant
    path('menus/', views.MenuRestaurantListView.as_view(), name='menu_list'),
    path('commandes/', views.CommandeRestaurantListView.as_view(), name='commande_list'),
    path('commandes/create/', views.CommandeRestaurantCreateView.as_view(), name='commande_create'),
    
    # Tableau de bord
    path('tableau-bord/', views.tableau_bord, name='tableau_bord'),
]
