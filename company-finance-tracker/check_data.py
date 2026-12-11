import sqlite3

conn = sqlite3.connect("company.db")
cur = conn.cursor()

for table in ["employees", "salary_payments", "income", "expenses"]:
    cur.execute(f"SELECT COUNT(*) FROM {table}")
    print(table, "->", cur.fetchone()[0], "rows")

conn.close()