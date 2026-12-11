import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

conn = sqlite3.connect("company.db")

monthly_query = """
SELECT
    m.month,
    COALESCE(i.total_income, 0)   AS total_income,
    COALESCE(e.total_expenses, 0) AS total_expenses,
    COALESCE(s.total_salaries, 0) AS total_salaries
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
monthly["profit_loss"] = (
    monthly["total_income"] - monthly["total_expenses"] - monthly["total_salaries"]
)

# Chart 1: Income vs Expenses vs Salaries
plt.figure(figsize=(12, 5))
plt.plot(monthly["month"], monthly["total_income"], label="Income", marker="o")
plt.plot(monthly["month"], monthly["total_expenses"], label="Expenses", marker="o")
plt.plot(monthly["month"], monthly["total_salaries"], label="Salaries", marker="o")
plt.xticks(rotation=90)
plt.title("Monthly Income vs Expenses vs Salaries")
plt.ylabel("Amount (Rs)")
plt.legend()
plt.tight_layout()
plt.savefig("chart1_income_expenses.png")
plt.close()

# Chart 2: Monthly profit/loss (green = profit, red = loss)
colors = ["green" if x >= 0 else "red" for x in monthly["profit_loss"]]
plt.figure(figsize=(12, 5))
plt.bar(monthly["month"], monthly["profit_loss"], color=colors)
plt.axhline(0, color="black", linewidth=0.8)
plt.xticks(rotation=90)
plt.title("Monthly Profit / Loss")
plt.ylabel("Amount (Rs)")
plt.tight_layout()
plt.savefig("chart2_profit_loss.png")
plt.close()

# Chart 3: Expense breakdown by category (pie)
exp = pd.read_sql_query(
    "SELECT category, SUM(amount) AS total FROM expenses GROUP BY category", conn
)
plt.figure(figsize=(7, 7))
plt.pie(exp["total"], labels=exp["category"], autopct="%1.1f%%", startangle=90)
plt.title("Expense Breakdown by Category")
plt.tight_layout()
plt.savefig("chart3_expense_breakdown.png")
plt.close()

conn.close()
print("3 charts saved in your project folder!")