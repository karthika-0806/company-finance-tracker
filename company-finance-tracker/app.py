import sqlite3
from contextlib import closing

import numpy as np
import pandas as pd
import streamlit as st
from pathlib import Path
from sklearn.linear_model import LinearRegression

st.set_page_config(page_title="Company Finance Tracker", layout="wide")

DB = str(Path(__file__).parent / "company.db")


def run_query(sql, params=()):
    with closing(sqlite3.connect(DB)) as conn:
        return pd.read_sql_query(sql, conn, params=params)


def run_insert(sql, params):
    with closing(sqlite3.connect(DB)) as conn:
        conn.execute(sql, params)
        conn.commit()


def load_monthly():
    df = run_query("""
        SELECT
            m.month,
            COALESCE(i.total_income, 0)   AS income,
            COALESCE(e.total_expenses, 0) AS expenses,
            COALESCE(s.total_salaries, 0) AS salaries
        FROM (SELECT month FROM income
              UNION SELECT month FROM expenses
              UNION SELECT month FROM salary_payments) m
        LEFT JOIN (SELECT month, SUM(amount) AS total_income FROM income GROUP BY month) i
               ON m.month = i.month
        LEFT JOIN (SELECT month, SUM(amount) AS total_expenses FROM expenses GROUP BY month) e
               ON m.month = e.month
        LEFT JOIN (SELECT month, SUM(amount_paid) AS total_salaries FROM salary_payments GROUP BY month) s
               ON m.month = s.month
        ORDER BY m.month
    """)
    df["profit_loss"] = df["income"] - df["expenses"] - df["salaries"]
    df["year"] = df["month"].str[:4]
    return df


st.title("🏢 Company Finance Tracker")

page = st.sidebar.radio(
    "Go to",
    ["Dashboard", "Add Data", "Year-End Report", "AI Forecast", "Alerts & Insights"],
)

monthly = load_monthly()
years = sorted(monthly["year"].unique(), reverse=True)

# ---------------- DASHBOARD ----------------
if page == "Dashboard":
    year = st.selectbox("Select year", years)
    data = monthly[monthly["year"] == year].set_index("month")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Income", f"Rs {data['income'].sum():,.0f}")
    c2.metric("Total Expenses", f"Rs {data['expenses'].sum():,.0f}")
    c3.metric("Total Salaries", f"Rs {data['salaries'].sum():,.0f}")
    c4.metric("Net Profit / Loss", f"Rs {data['profit_loss'].sum():,.0f}")

    st.subheader("Income vs Expenses vs Salaries")
    st.line_chart(data[["income", "expenses", "salaries"]])

    st.subheader("Monthly Profit / Loss")
    st.bar_chart(data["profit_loss"])

    st.subheader("Monthly table")
    st.dataframe(data.drop(columns="year").round(0))

# ---------------- ADD DATA ----------------
elif page == "Add Data":
    st.subheader("Add new records")
    tab1, tab2, tab3 = st.tabs(["Income", "Expense", "Salary payment"])

    with tab1:
        with st.form("income_form", clear_on_submit=True):
            y = st.number_input("Year", 2020, 2100, 2026, key="iy")
            m = st.selectbox("Month", list(range(1, 13)), key="im")
            source = st.selectbox("Source", ["Product Sales", "Services", "Consulting"])
            amount = st.number_input("Amount (Rs)", min_value=0.0, step=1000.0, key="ia")
            if st.form_submit_button("Save income"):
                run_insert(
                    "INSERT INTO income (month, source, amount) VALUES (?, ?, ?)",
                    (f"{int(y)}-{m:02d}", source, amount),
                )
                st.success("Income saved!")

    with tab2:
        with st.form("expense_form", clear_on_submit=True):
            y = st.number_input("Year", 2020, 2100, 2026, key="ey")
            m = st.selectbox("Month", list(range(1, 13)), key="em")
            category = st.selectbox(
                "Category",
                ["Rent", "Electricity", "Marketing", "Internet & Phone", "Supplies", "Travel", "Other"],
            )
            amount = st.number_input("Amount (Rs)", min_value=0.0, step=500.0, key="ea")
            if st.form_submit_button("Save expense"):
                run_insert(
                    "INSERT INTO expenses (month, category, amount) VALUES (?, ?, ?)",
                    (f"{int(y)}-{m:02d}", category, amount),
                )
                st.success("Expense saved!")

    with tab3:
        emps = run_query("SELECT emp_id, name, monthly_salary FROM employees")
        with st.form("salary_form", clear_on_submit=True):
            name = st.selectbox("Employee", emps["name"])
            y = st.number_input("Year", 2020, 2100, 2026, key="sy")
            m = st.selectbox("Month", list(range(1, 13)), key="sm")
            row = emps[emps["name"] == name].iloc[0]
            amount = st.number_input(
                "Amount paid (Rs)", min_value=0.0, value=float(row["monthly_salary"]), step=500.0
            )
            if st.form_submit_button("Save salary payment"):
                run_insert(
                    "INSERT INTO salary_payments (emp_id, month, amount_paid) VALUES (?, ?, ?)",
                    (int(row["emp_id"]), f"{int(y)}-{m:02d}", amount),
                )
                st.success("Salary payment saved!")

# ---------------- YEAR-END REPORT ----------------
elif page == "Year-End Report":
    year = st.selectbox("Select year", years)
    data = monthly[monthly["year"] == year]

    total_income = data["income"].sum()
    total_expenses = data["expenses"].sum()
    total_salaries = data["salaries"].sum()
    net = data["profit_loss"].sum()

    st.header(f"Year-End Report: {year}")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Income", f"Rs {total_income:,.0f}")
    c2.metric("Expenses", f"Rs {total_expenses:,.0f}")
    c3.metric("Salaries", f"Rs {total_salaries:,.0f}")
    c4.metric("Net result", f"Rs {net:,.0f}", delta="Profit" if net >= 0 else "Loss")

    best = data.loc[data["profit_loss"].idxmax()]
    worst = data.loc[data["profit_loss"].idxmin()]
    st.write(f"**Best month:** {best['month']} (Rs {best['profit_loss']:,.0f})")
    st.write(f"**Worst month:** {worst['month']} (Rs {worst['profit_loss']:,.0f})")
    if total_income > 0:
        st.write(f"**Salaries as % of income:** {total_salaries / total_income * 100:.1f}%")
    st.write(f"**Loss-making months:** {(data['profit_loss'] < 0).sum()}")

    st.subheader("Expenses by category")
    cat = run_query(
        "SELECT category, SUM(amount) AS total FROM expenses "
        "WHERE SUBSTR(month, 1, 4) = ? GROUP BY category ORDER BY total DESC",
        (year,),
    )
    st.bar_chart(cat.set_index("category"))

    csv = data.drop(columns="year").round(2).to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download monthly report (CSV)", csv, f"report_{year}.csv", "text/csv"
    )

# ---------------- AI FORECAST ----------------
elif page == "AI Forecast":
    st.subheader("AI Forecast: next 12 months")

    # Use only complete months, so a half-entered month doesn't confuse the model
    complete = monthly[
        (monthly["income"] > 0) & (monthly["expenses"] > 0) & (monthly["salaries"] > 0)
    ].copy()

    if len(complete) < 12:
        st.warning("Need at least 12 complete months of data to forecast.")
        st.stop()

    complete["t"] = complete["month"].str[:4].astype(int) * 12 + complete["month"].str[5:7].astype(int)
    complete["m"] = complete["month"].str[5:7].astype(int)

    def make_X(t_values, m_values):
        X = pd.DataFrame({"t": list(t_values)})
        for k in range(2, 13):
            X[f"m{k}"] = (np.array(list(m_values)) == k).astype(int)
        return X

    last_t = complete["t"].max()
    future_t = [last_t + i for i in range(1, 13)]
    future_m = [((t - 1) % 12) + 1 for t in future_t]
    future_labels = [f"{(t - 1) // 12}-{m:02d}" for t, m in zip(future_t, future_m)]

    X_train = make_X(complete["t"], complete["m"])
    X_future = make_X(future_t, future_m)

    result = pd.DataFrame({"month": future_labels})
    for col in ["income", "expenses", "salaries"]:
        model = LinearRegression().fit(X_train, complete[col])
        result[col] = model.predict(X_future)
    result["profit"] = result["income"] - result["expenses"] - result["salaries"]
    result = result.set_index("month")

    c1, c2, c3 = st.columns(3)
    c1.metric("Predicted income", f"Rs {result['income'].sum():,.0f}")
    c2.metric("Predicted expenses + salaries", f"Rs {(result['expenses'] + result['salaries']).sum():,.0f}")
    c3.metric("Predicted profit", f"Rs {result['profit'].sum():,.0f}")

    st.line_chart(result[["income", "expenses", "salaries", "profit"]])
    st.dataframe(result.round(0))
    st.caption("Model: Linear Regression with a trend and month-of-year seasonality, trained on your complete months.")

# ---------------- ALERTS & INSIGHTS ----------------
elif page == "Alerts & Insights":
    st.subheader("Abnormal spending alerts")
    sens = st.slider("Sensitivity (lower = more alerts)", 1.0, 3.0, 1.5, 0.1)

    exp = run_query(
        "SELECT month, category, SUM(amount) AS amount FROM expenses GROUP BY month, category"
    )
    stats = exp.groupby("category")["amount"].agg(["mean", "std"]).reset_index()
    exp = exp.merge(stats, on="category")
    exp["z_score"] = (exp["amount"] - exp["mean"]) / exp["std"].replace(0, np.nan)
    flagged = exp[exp["z_score"] > sens].sort_values("z_score", ascending=False)

    if flagged.empty:
        st.success("No unusually high spending found.")
    else:
        for _, r in flagged.iterrows():
            st.warning(
                f"{r['category']} in {r['month']}: Rs {r['amount']:,.0f} "
                f"(normal is about Rs {r['mean']:,.0f})"
            )

    st.subheader("Smart suggestions")
    year = st.selectbox("Select year", years)
    data = monthly[monthly["year"] == year]
    income = data["income"].sum()
    salaries = data["salaries"].sum()
    net = data["profit_loss"].sum()

    if income > 0:
        sal_pct = salaries / income * 100
        margin = net / income * 100
        if sal_pct > 50:
            st.error(f"Salaries are {sal_pct:.1f}% of income, which is high. Review staffing costs.")
        else:
            st.info(f"Salaries are {sal_pct:.1f}% of income, which is in a healthy range.")
        st.info(f"Profit margin for {year}: {margin:.1f}%")

    loss_months = int((data["profit_loss"] < 0).sum())
    if loss_months:
        st.error(f"{loss_months} loss-making month(s) in {year}.")

    prev = str(int(year) - 1)
    cat = run_query(
        "SELECT SUBSTR(month,1,4) AS year, category, SUM(amount) AS total "
        "FROM expenses GROUP BY year, category"
    )
    cur_c = cat[cat["year"] == year].set_index("category")["total"]
    prev_c = cat[cat["year"] == prev].set_index("category")["total"]
    growth = ((cur_c - prev_c) / prev_c * 100).dropna().sort_values(ascending=False)
    if not growth.empty:
        top = growth.index[0]
        st.info(f"Fastest-growing expense vs {prev}: {top} ({growth.iloc[0]:+.1f}%)")
