
import csv
import random
from datetime import date, timedelta

# Reproducible random data
random.seed(42)

# CSV output filename
filename = "sales_data.csv"

# Dataset date range: 3 months
start_date = date(2026, 9, 1)
end_date = date(2026, 11, 30)

# Branches
branches = [
    "Chennai",
    "Coimbatore",
    "Madurai",
    "Trichy",
    "Salem"
]

# Products and categories
products = {
    "Electronics": {
        "Laptop": (35000, 75000),
        "Mobile": (10000, 45000),
        "Headphones": (500, 5000),
        "Keyboard": (500, 3000),
        "Mouse": (200, 1500)
    },
    "Clothing": {
        "T-Shirt": (300, 1200),
        "Jeans": (800, 2500),
        "Shirt": (500, 2000),
        "Jacket": (1200, 4000)
    },
    "Grocery": {
        "Rice": (40, 100),
        "Oil": (100, 250),
        "Sugar": (40, 80),
        "Wheat": (30, 70)
    },
    "Furniture": {
        "Chair": (1000, 5000),
        "Table": (2000, 10000),
        "Sofa": (10000, 40000),
        "Bed": (8000, 30000)
    }
}

payment_methods = [
    "Cash",
    "UPI",
    "Credit Card",
    "Debit Card",
    "Net Banking"
]

# Generate all possible dates
date_range = (end_date - start_date).days

records = []

for i in range(1, 1001):

    order_id = f"ORD{i:04d}"

    order_date = start_date + timedelta(
        days=random.randint(0, date_range)
    )

    branch = random.choice(branches)

    category = random.choice(list(products.keys()))

    product = random.choice(list(products[category].keys()))

    min_price, max_price = products[category][product]

    unit_price = round(
        random.uniform(min_price, max_price), 2
    )

    quantity = random.randint(1, 10)

    revenue = round(quantity * unit_price, 2)

    # Some orders have returned items
    return_quantity = 0

    if random.random() < 0.15:
        return_quantity = random.randint(1, quantity)

    payment_method = random.choice(payment_methods)

    records.append([
        order_id,
        order_date.strftime("%Y-%m-%d"),
        branch,
        product,
        category,
        quantity,
        unit_price,
        revenue,
        return_quantity,
        payment_method
    ])

# Write records into CSV
headers = [
    "Order_ID",
    "Order_Date",
    "Branch",
    "Product",
    "Category",
    "Quantity",
    "Unit_Price",
    "Revenue",
    "Return_Quantity",
    "Payment_Method"
]

with open(filename, "w", newline="", encoding="utf-8") as file:

    writer = csv.writer(file)

    writer.writerow(headers)

    writer.writerows(records)

print("CSV file generated successfully!")
print("Filename:", filename)
print("Total Records:", len(records))
print("Date Range:", start_date, "to", end_date)

