from django import forms
from .models import (
    Reservation, Facture, CommandeRestaurant, Menage,
    CommandeMenu, Client
)


class ReservationForm(forms.ModelForm):
    """Formulaire pour créer une réservation"""
    class Meta:
        model = Reservation
        fields = ['client', 'chambre', 'date_arrivee', 'date_depart']
        widgets = {
            'client': forms.Select(attrs={'class': 'form-control'}),
            'chambre': forms.Select(attrs={'class': 'form-control'}),
            'date_arrivee': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'date_depart': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
        }


class FactureForm(forms.ModelForm):
    """Formulaire pour créer une facture"""
    class Meta:
        model = Facture
        fields = ['reservation', 'montant_restaurant']
        widgets = {
            'reservation': forms.Select(attrs={'class': 'form-control'}),
            'montant_restaurant': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01'
            }),
        }


class CommandeRestaurantForm(forms.ModelForm):
    """Formulaire pour créer une commande restaurant"""
    class Meta:
        model = CommandeRestaurant
        fields = ['reservation', 'client']
        widgets = {
            'reservation': forms.Select(attrs={
                'class': 'form-control',
                'required': False
            }),
            'client': forms.Select(attrs={
                'class': 'form-control',
                'required': False
            }),
        }


class MenageForm(forms.ModelForm):
    """Formulaire pour enregistrer une opération de ménage"""
    articles_remis = forms.MultipleChoiceField(
        required=True,
        widget=forms.CheckboxSelectMultiple,
        label="Articles remis"
    )
    
    class Meta:
        model = Menage
        fields = ['chambre', 'nettoyeuse', 'notes']
        widgets = {
            'chambre': forms.Select(attrs={'class': 'form-control'}),
            'nettoyeuse': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nom de la nettoyeuse'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Notes supplémentaires'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from .models import Article
        self.fields['articles_remis'].choices = [
            (a.id, a.get_nom_display()) for a in Article.objects.all()
        ]
