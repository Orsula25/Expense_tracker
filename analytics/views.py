from django.shortcuts import render, redirect, get_object_or_404
from .models import Expense, models
from .forms import ExpenseForm
from django.db.models import Sum,Case,When, F, Value
from django.db.models.functions import TruncMonth
import matplotlib.pyplot as plt 
import numpy as np 
from io import BytesIO
import base64, io
from django.http import JsonResponse
from django.shortcuts import render
from django.core.paginator import Paginator
from .models import Expense
from django.urls import path
import csv
from django.contrib import messages
from datetime import datetime
from django.core.exceptions import ValidationError
from django.shortcuts import render
from django.contrib.auth.decorators import login_required


# Create your views here.
@login_required
def expense_list(request):
#recuperer les depense et revenus 
    expenses = Expense.objects.all().order_by('-date')
  
   
#grouper les dépense par moi par moi


    monthly_expenses = (
        expenses
        .annotate(month=TruncMonth('date'))  # Grouper par mois
        .values('month')  # Sélectionner uniquement le mois
        .annotate(
            total_expense=Sum(
                Case(
                    When(type_de_transaction='Expense', then=F('montant')),
                    default=Value(0),
                    output_field=models.DecimalField()
                )
            ),
            total_income=Sum(
                Case(
                    When(type_de_transaction='Income', then=F('montant')),
                    default=Value(0),
                    output_field=models.DecimalField()
                )
          
            )

        )
        .order_by('month')  # Trier par mois
    )
    
    all_months = [datetime(year=2024, month=m, day=1).strftime('%Y-%m') for m in range(1, 13)]
    monthly_data = {month['month'].strftime('%Y-%m'): {'total_expense': month['total_expense'] or 0, 'total_income': month['total_income'] or 0} for month in monthly_expenses}


# Extraire les données pour le graphique  
    months = []
    expenses_data = []
    incomes_data = []

# Parcours de chaque élément dans monthly_expenses
    for month in all_months:
        months.append(month)
        expenses_data.append(monthly_data.get(month, {}).get('total_expense', 0))
        incomes_data.append(monthly_data.get(month, {}).get('total_income', 0))

    fig, ax = plt.subplots(figsize=(15, 8))  # Créer un objet figure et axe

    # Définir la largeur des barres
    bar_width = 0.35

    # Position des barres
    x = range(len(months))

    # Tracer les barres pour les dépenses et les revenus
    ax.bar(x, expenses_data, width=bar_width, label='Dépenses', color='red', align='center')
    ax.bar([p + bar_width for p in x], incomes_data, width=bar_width, label='Revenus', color='green', align='center')

    # Ajouter des titres et labels
    ax.set_title('Revenus vs Dépenses Mensuels')
    ax.set_xlabel('Mois')
    ax.set_ylabel('Montant (€)')
    ax.set_xticks([p + bar_width / 2 for p in x])  # Placer les mois au centre des barres
    ax.set_xticklabels(months, rotation=45)
    ax.legend()
    ax.grid(True, axis='y')  # Ajouter une grille horizontale
    # Set larger font sizes for readability
    ax.tick_params(axis='x', labelsize=12)  # Larger font for x-axis labels
    ax.tick_params(axis='y', labelsize=12)  # Larger font for y-axis labels
    # Enregistrer le graphique dans un buffer mémoire
    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)

    # Convertir l'image en base64
    img_base64 = base64.b64encode(buf.getvalue()).decode('utf-8')


        
# je Calcule le total des dépenses et revenus (général pas par mois) (aggregate)execute des calculs direcement dans la bd et récupere le résulatat 
    total_expense = expenses.filter(type_de_transaction = 'Expense').aggregate(Sum('montant'))['montant__sum'] or 0 # filter pour filtrer uniquement les "depenses" , aggregate(sum(montat)): fait la sum de tout les montant directement ds la db , ['montant__sum'] accède au résultat de la somme  sinon retourne 0
    total_income = expenses.filter(type_de_transaction = 'Income').aggregate(Sum('montant'))['montant__sum'] or 0 



       # Pagination
    paginator = Paginator(expenses, 7)  # Show 7 results per page
    page_number = request.GET.get('page')  # Get the current page number from the URL
    page_obj = paginator.get_page(page_number)  # Get the page object for the current page

    return render (request, 'analytics/expense_list.html', {
        'total_expense':float(total_expense),
        'total_income':float(total_income),
        'monthly_expenses': monthly_expenses,
        'expenses' : expenses,
        'graph_img': img_base64,
        'page_obj': page_obj

    })

@login_required
def add_expense(request):
    if request.method == 'POST':#on vérifie que la requette est un poste , si c'est le cas , ça veut dire que l'utlisateur à soumis un formulaire 
        form = ExpenseForm(request.POST) #on initialise le formualire  ExpenseForm (défini dans forms.py) avec les données envoyées par le formulaire (via request.POST).
        if form.is_valid(): #vérifier que les données envoyés par utilisateur ou admin est valide en tant que mormulaire
            form.save() #si le formulaire est valise on enregiste les donnée
            return redirect('expense_list') # après l'enregstement on redirige l'utlisateur vers la page principale
    else:
        form = ExpenseForm()# si la requelle n'est pas "poste (formulaire )"alors on réinitialise la page
    return render(request, 'analytics/add_expense.html', {'form': form}) #retourner le formulaire 


@login_required
def delete_expense(request,  expense_id):
    expense = get_object_or_404(Expense, id=expense_id)
    if request.method == 'POST':
        expense.delete()
        return redirect('expense_list') #Redirige vers la page de la liste des transactions après suppression.
    return render(request, 'analytics/delete_confirm.html',{'expense_id': expense_id})



@login_required
def resume_fin(request):
    # Récupérer les totaux de dépenses et de revenus
    total_expense = Expense.objects.filter(type_de_transaction='Expense').aggregate(Sum('montant'))['montant__sum'] or 0
    total_income = Expense.objects.filter(type_de_transaction='Income').aggregate(Sum('montant'))['montant__sum'] or 0
    suivi_financier = total_income - total_expense  # Calcul du solde restant
    
    # Récupérer les 5 dernières transactions
    recent_transactions = Expense.objects.order_by('-date')[:5]
    
    # créer le graphique 
    labels = ['Revenus', 'Dépenses']
    values = [total_income, total_expense]
    colors=['#99ff99', '#ff6666'] 

    
       #création de fig et ax
    figure, axes = plt.subplots(figsize=(12,6))
    axes.pie(values, labels=labels, autopct='%1.1f%%', startangle=90, colors=colors)
    axes.set_title('Répartition des Revenus et Dépenses ', fontsize=18, fontweight='bold', color='#05324C')
    # Equal aspect ratio pour que le cercle soit dessiné comme un cercle
    axes.axis('equal')

     # Enregistrer le graphique dans un tampon mémoire pour l'affichage sur la page

    buf = BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)

    # Convertir l'image en base64 pour l'affichage dans un template HTML
    image_data = base64.b64encode(buf.getvalue()).decode('utf-8')  # Encodage en base64
    buf.close()
    

       # créer le graphique en secteur 
   
    
    return render(request, 'analytics/home.html', {
        'total_expense': total_expense,
        'total_income': total_income,
        'suivi_financier': suivi_financier,
        'recent_transactions': recent_transactions,
        'image_data': image_data

    })

@login_required
def upload_csv(request):
    if request.method == 'POST' and request.FILES['csv_file']:
        csv_file = request.FILES['csv_file']
        
        try:
            # Open and read the CSV file
            decoded_file = csv_file.read().decode('utf-8').splitlines()
            csv_reader = csv.reader(decoded_file)
            
            # Skip the header row if present
            next(csv_reader)
            
            # Loop through each row in the CSV file
            for row in csv_reader:
                # Assuming your CSV file has the same fields as your model
                titre = row[0]
                montant = row[1]
                date = row[2]
                catégorie = row[3]
                type_de_transaction = row[4]
                description = row[5]
                
                # Create the Expense object
                expense = Expense(
                    titre=titre, 
                    montant=montant, 
                    date=date, 
                    catégorie=catégorie, 
                    type_de_transaction=type_de_transaction, 
                    description=description
                )
                
                # Perform validation before saving the object
                try:
                    expense.full_clean()  # Validate the model instance
                    expense.save()  # Save the instance to the database
                except ValidationError as e:
                    # Handle validation error (e.g., log it or print it)
                    messages.error(request, f"Validation error for row: {row} - {e}")
                    continue  # Skip this row if there is a validation error
            
            # If everything is okay, show success message
            messages.success(request, "Le fichier CSV a été importé avec succès.")
        except Exception as e:
            # Catch any other exception (e.g., file reading errors)
            messages.error(request, f"Erreur lors de l'importation du fichier CSV: {e}")
        
        # Redirect to the page that lists expenses
        return redirect('expense_list')  # Adjust 'expense_list' to match the actual URL pattern name
    
    # Render the form to upload CSV if the request is not a POST
    return render(request, 'expense_list.html')

def page_publique(request):
    return render(request, 'accueil.html')

def logout_message(request):
    return render(request, 'logout.html')