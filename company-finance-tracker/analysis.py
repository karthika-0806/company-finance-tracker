import sqlite3
import pandas as pd

conn = sqlite3.connect("company.db")

# 1. Monthly summary: income, expenses, salaries, profit/loss
monthly_query = """
SELECT
    m.month,
    COALESCE(i.total_income, 0)    AS total_income,
    COALESCE(e.total_expenses, 0)  AS total_expenses,
    COALESCE(s.total_salaries, 0)  AS total_salaries,
    COALESCE(i.total_income, 0)
      - COALESCE(e.total_expenses, 0)
      - COALESCE(s.total_salaries, 0) AS profit_loss
FROM (SELECT DISTINCT month FROM income) m
LEFT JOIN (SELECT month, SUM(amount) AS total_income FROM income GROUP BY month) i
       ON m.month = i.month
LEFT JOIN (SELECT month, SUM(amount) AS total_expenses FROM expenses GROUP BY month) e
       ON m.month = e.month
LEFT JOIN (SELECT month, SUM(amount_paid) AS total_salaries FROM salary_payments GROUP BY month) s
       ON m.month = s.month
ORDER BY m.month
"""
monthly = pd.read_sql_query(monthly_query, conn)
monthly["status"] = monthly["profit_loss"].apply(lambda x: "Profit" if x >= 0 else "Loss")

print("MONTHLY SUMMARY")
print(monthly.round(0).to_string(index=False))

# 2. Yearly summary
monthly["year"] = monthly["month"].str[:4]
yearly = monthly.groupby("year")[
    ["total_income", "total_expenses", "total_salaries", "profit_loss"]
].sum()
yearly["salary_%_of_income"] = (yearly["total_salaries"] / yearly["total_income"] * 100).round(1)

print("\nYEARLY SUMMARY")
print(yearly.round(0).to_string())

# 3. Best and worst month of each year
print("\nBEST AND WORST MONTH PER YEAR")
for year, group in monthly.groupby("year"):
    best = group.loc[group["profit_loss"].idxmax()]
    worst = group.loc[group["profit_loss"].idxmin()]
    print(f"{year}: Best = {best['month']} ({best['profit_loss']:,.0f}), "
          f"Worst = {worst['month']} ({worst['profit_loss']:,.0f})")

# 4. Expense breakdown by category for each year
expense_query = """
SELECT SUBSTR(month, 1, 4) AS year, category, SUM(amount) AS total
FROM expenses
GROUP BY year, category
ORDER BY year, total DESC
"""
print("\nEXPENSES BY CATEGORY")
print(pd.read_sql_query(expense_query, conn).round(0).to_string(index=False))

conn.close()