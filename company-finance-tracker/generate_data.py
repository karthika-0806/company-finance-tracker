import sqlite3
import random

random.seed(42)  # makes the random data the same every time you run it

conn = sqlite3.connect("company.db")
cur = conn.cursor()

# Clear old data so you can re-run safely
for table in ["salary_payments", "income", "expenses", "employees"]:
    cur.execute(f"DELETE FROM {table}")

# 1. Employees
employees = [
    (1, "Arun", "Sales", 35000),
    (2, "Priya", "Sales", 32000),
    (3, "Karthik", "Tech", 55000),
    (4, "Divya", "Tech", 50000),
    (5, "Suresh", "Operations", 28000),
    (6, "Meena", "HR", 38000),
    (7, "Rahul", "Marketing", 36000),
    (8, "Anitha", "Accounts", 34000),
]
cur.executemany("INSERT INTO employees VALUES (?, ?, ?, ?)", employees)

# 2. Months: Jan 2024 to Dec 2025 (24 months)
months = [f"{y}-{m:02d}" for y in (2024, 2025) for m in range(1, 13)]

income_sources = ["Product Sales", "Services", "Consulting"]
expense_categories = {
    "Rent": (40000, 40000),
    "Electricity": (6000, 12000),
    "Marketing": (15000, 40000),
    "Internet & Phone": (3000, 5000),
    "Supplies": (8000, 20000),
    "Travel": (5000, 25000),
}

for i, month in enumerate(months):
    # Salaries (everyone is paid, with a small bonus in December)
    for emp_id, name, dept, salary in employees:
        paid = salary * 1.10 if month.endswith("-12") else salary
        cur.execute(
            "INSERT INTO salary_payments (emp_id, month, amount_paid) VALUES (?, ?, ?)",
            (emp_id, month, round(paid, 2)),
        )

    # Income grows slowly over time, with festival-season boosts (Oct-Dec)
    growth = 1 + (i * 0.015)
    season = 1.25 if month[-2:] in ("10", "11", "12") else 1.0
    for source in income_sources:
        base = random.randint(90000, 160000)
        amount = round(base * growth * season, 2)
        cur.execute(
            "INSERT INTO income (month, source, amount) VALUES (?, ?, ?)",
            (month, source, amount),
        )

    # Expenses
    for category, (low, high) in expense_categories.items():
        amount = round(random.uniform(low, high), 2)
        cur.execute(
            "INSERT INTO expenses (month, category, amount) VALUES (?, ?, ?)",
            (month, category, amount),
        )

conn.commit()
conn.close()
print("Sample data inserted successfully!")