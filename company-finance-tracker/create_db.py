import sqlite3

conn = sqlite3.connect("company.db")
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS employees (
    emp_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    department TEXT,
    monthly_salary REAL
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS salary_payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    emp_id INTEGER,
    month TEXT,          -- format: YYYY-MM
    amount_paid REAL,
    FOREIGN KEY (emp_id) REFERENCES employees(emp_id)
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS income (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    month TEXT,
    source TEXT,
    amount REAL
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    month TEXT,
    category TEXT,       -- rent, electricity, marketing, etc.
    amount REAL
)
""")

conn.commit()
conn.close()
print("Database and tables created successfully!")