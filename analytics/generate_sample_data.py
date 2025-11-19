import csv
import random
from faker import Faker
from datetime import datetime, timedelta

# Initialize Faker to generate random data
fake = Faker('fr_FR')

# Define possible categories and types of transactions
categories = ['food','transport', 'housing', 'entertainment','health', 'education','utilities', 'Salary','other']

transaction_types = ['Expense', 'Income']

# Function to create random dates for the year
def generate_dates_for_year(year):
    start_date = datetime(year, 1, 1)
    end_date = datetime(year, 11, 20)
    delta = end_date - start_date
    return [start_date + timedelta(days=random.randint(0, delta.days)) for _ in range(100)]

# Function to create the random data
def generate_random_data(num_rows, year):
    data = []
    dates = generate_dates_for_year(year)
    for i in range(num_rows):
        titre = fake.word().capitalize()  # Random word as title
        montant = round(random.uniform(5.0, 1000.0), 2)  # Random amount between 5 and 500
        date = dates[i].strftime('%Y-%m-%d')  # Format the date as YYYY-MM-DD
        catégorie = random.choice(categories)  # Random category
        type_de_transaction = random.choice(transaction_types)  # Random type of transaction
        description = fake.sentence(nb_words=6)  # Random sentence for description
        data.append([titre, montant, date, catégorie, type_de_transaction, description])
    return data

# Define the file path for the CSV file
file_path = 'sample_expenses.csv'

# Get the current year
current_year = datetime.now().year

# Generate 100 rows of random data
random_data = generate_random_data(2, current_year)

# Write the data to a CSV file
with open(file_path, 'w', newline='', encoding='utf-8') as csvfile:
    csv_writer = csv.writer(csvfile)
    
    # Write the header
    csv_writer.writerow(['titre', 'montant', 'date', 'catégorie', 'type_de_transaction', 'description'])
    
    # Write the random data
    csv_writer.writerows(random_data)

print(f"CSV file '{file_path}' with 100 rows of data created successfully for the year {current_year}!")
