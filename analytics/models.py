from django.db import models


# Create your models here.
class Expense(models.Model):

    TRANSACTION_TYPE_CHOICES = [
        ('Expense','Dépense'),
        ('Income','Revenu' ),
    ]

    titre = models.CharField(max_length=250)
    montant = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateField() 
    catégorie = models.CharField(max_length=250, choices= [
        ('food', 'Nourriture'), 
        ('transport', 'Transport'),
        ('housing', 'Logement'),
        ('entertainment', 'Loisirs'),
        ('health', 'Santé'),
        ('education', 'Éducation'),
        ('utilities', 'Utilités'),  
        ('Salary','Salaire'),
        ('other', 'Autre'),
    ]) 
    description = models.TextField(blank=True)

    type_de_transaction = models.CharField(max_length=7, choices=TRANSACTION_TYPE_CHOICES, default='Expense')

    def __str__(self):
        return f"{self.titre} - {self.montant}€ ({self.type_de_transaction})"
