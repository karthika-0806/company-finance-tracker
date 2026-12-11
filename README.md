# Company Finance Tracker (with AI Forecasting)

A web app that helps a business owner record staff salaries, monthly income and expenses, see profit or loss for each month, and get a year-end report. It also uses machine learning to forecast the next 12 months and to flag abnormal spending.

> The data in this project is **simulated** (generated with Python) because real company data is private. The same code works with real records.

## Features
- **Dashboard:** income, expenses, salaries, and profit/loss by month, with charts
- **Add Data:** forms to save income, expenses, and salary payments to the database
- **Year-End Report:** totals, best and worst month, salary percentage of income, expense breakdown, and CSV download
- **AI Forecast:** predicts income, expenses, salaries, and profit for the next 12 months (Linear Regression with trend and month-of-year seasonality)
- **Alerts & Insights:** flags unusually high expenses (z-score method) and gives suggestions

## Tech stack
Python, SQLite, SQL, pandas, NumPy, scikit-learn, Streamlit

## Run locally
```
pip install -r requirements.txt
python create_db.py
python generate_data.py
python -m streamlit run app.py
```

## Project files
- `create_db.py`: creates the database tables
- `generate_data.py`: generates 24 months of sample data
- `analysis.py`: SQL queries for monthly and yearly summaries
- `charts.py`: matplotlib charts
- `forecast.py`: forecasting model with train/test evaluation
- `app.py`: the Streamlit dashboard
- Live demo: https://company-finance-tracker-ntlyt5frmwap6jpytrnb9i.streamlit.app/

