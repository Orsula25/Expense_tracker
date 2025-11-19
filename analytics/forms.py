from django import forms
from .models import Expense
from django.contrib.auth.forms import AuthenticationForm

class ExpenseForm(forms.ModelForm):

    date = forms.DateField(
    widget=forms.DateInput(attrs={'type' : 'date'})
    )
    class Meta: #classe interne qui contient des informations sur le formulaire et le modèle auquel il est lié.
        model = Expense # relie le formulaire au modèle Expense
        fields =  ['titre', 'montant', 'date', 'catégorie', 'description', 'type_de_transaction'] #fields est une liste des champs du modèle Expense qui seront inclus dans le formulaire


class CustomLoginForm(AuthenticationForm):
    def confirm_login_allowed(self, user):
        if not user.is_active:
            raise forms.ValidationError("Ce compte est inactif.", code='inactive')


