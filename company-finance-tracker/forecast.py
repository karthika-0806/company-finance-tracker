import sqlite3
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error

conn = sqlite3.connect("company.db")

query = """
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
df = pd.read_sql_query(query, conn)
conn.close()

df["profit_loss"] = df["total_income"] - df["total_expenses"] - df["total_salaries"]

# Features: time index + calendar month number
df["t"] = np.arange(len(df))
df["month_num"] = df["month"].str[-2:].astype(int)

# One-hot encode the month so the model can learn seasonality (festival months)
X = pd.get_dummies(df[["t", "month_num"]], columns=["month_num"], drop_first=True)

def train_and_forecast(target):
    y = df[target]

    # Test the model: train on first 18 months, test on last 6
    X_train, X_test = X.iloc[:18], X.iloc[18:]
    y_train, y_test = y.iloc[:18], y.iloc[18:]
    test_model = LinearRegression().fit(X_train, y_train)
    mae = mean_absolute_error(y_test, test_model.predict(X_test))
    print(f"{target}: average error on test months = Rs {mae:,.0f}")

    # Final model: train on all 24 months, predict the next 12
    model = LinearRegression().fit(X, y)
    future_t = np.arange(len(df), len(df) + 12)
    future_months = [f"2026-{m:02d}" for m in range(1, 13)]
    future = pd.DataFrame({"t": future_t, "month_num": range(1, 13)})
    X_future = pd.get_dummies(future, columns=["month_num"], drop_first=True)
    X_future = X_future.reindex(columns=X.columns, fill_value=0)
    return future_months, model.predict(X_future)

months_f, income_f = train_and_forecast("total_income")
_, expenses_f = train_and_forecast("total_expenses")
_, salaries_f = train_and_forecast("total_salaries")

forecast = pd.DataFrame({
    "month": months_f,
    "pred_income": income_f,
    "pred_expenses": expenses_f,
    "pred_salaries": salaries_f,
})
forecast["pred_profit"] = (
    forecast["pred_income"] - forecast["pred_expenses"] - forecast["pred_salaries"]
)

print("\nFORECAST FOR 2026")
print(forecast.round(0).to_string(index=False))
print(f"\nPredicted 2026 total profit: Rs {forecast['pred_profit'].sum():,.0f}")

# Chart: actual vs forecast profit
plt.figure(figsize=(12, 5))
plt.plot(df["month"], df["profit_loss"], label="Actual profit (2024-2025)", marker="o")
plt.plot(forecast["month"], forecast["pred_profit"], label="Forecast (2026)",
         marker="o", linestyle="--")
plt.xticks(rotation=90)
plt.title("Profit: Actual vs Forecast")
plt.ylabel("Amount (Rs)")
plt.legend()
plt.tight_layout()
plt.savefig("chart4_forecast.png")
plt.close()
print("Saved chart4_forecast.png")