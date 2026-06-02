# SmartBudget AI

A production-ready, hackathon-winning personal finance platform built with **Streamlit**, **Python**, and **SQLite**.

## Features

- **Authentication** — Signup, login, password hashing (PBKDF2), sessions, profile
- **Dashboard** — Balance, income/expense metrics, health score, charts
- **Income & Expenses** — Full CRUD, categories, CSV import/export
- **Budget Planning** — Category budgets, utilization tracking, alerts
- **AI Financial Advisor** — OpenAI/Claude API + smart rules fallback
- **Smart Insights** — Overspending detection, ML forecasts, trend analysis
- **Savings Goals** — Progress tracking, deadline reminders
- **Bill Reminders** — Recurring bills, due date alerts
- **Investments** — Stocks, MF, Crypto, SIP, P&L tracking
- **Loans** — EMI calculator, payment tracker
- **Reports** — Monthly/quarterly/yearly, PDF/Excel/CSV export
- **Analytics** — Pie, bar, line charts, cashflow visualization
- **Gamification** — Streaks, badges, points
- **Admin Panel** — User management, system stats
- **Dark/Light Mode** — Theme toggle in profile
- **Multi-currency** — INR, USD, EUR, GBP, JPY, AUD

## Installation

```bash
cd Budget_Manager
pip install -r requirements.txt
python -m streamlit run app.py
```

Open **http://localhost:8501**

## Default Admin Account

| Field    | Value        |
|----------|--------------|
| Username | `admin`      |
| Password | `Admin@123`  |

## AI Advisor (Optional)

Set environment variables for full AI chat:

```bash
set OPENAI_API_KEY=sk-...
# or
set ANTHROPIC_API_KEY=sk-ant-...
```

Without API keys, the advisor runs in **Smart Rules Mode** with personalized financial logic.

## Project Structure

```
Budget_Manager/
├── app.py                 # Main entry point
├── requirements.txt
├── smartbudget.db         # Auto-created SQLite database
├── database/
│   ├── schema.sql         # Full schema with FK relationships
│   └── db.py
├── auth/
│   └── auth.py            # Auth & password hashing
├── services/
│   └── data.py            # All CRUD operations
├── components/
│   ├── ui.py              # Theme & UI components
│   └── charts.py          # Plotly chart helpers
├── utils/
│   ├── currency.py
│   ├── export.py          # PDF, Excel, CSV
│   ├── ml.py              # ML predictions
│   ├── notifications.py
│   ├── validators.py
│   └── helpers.py
├── views/                 # Streamlit page modules
└── docs/                  # Architecture & pitch docs
```

## Security

- PBKDF2-SHA256 password hashing (260,000 iterations)
- Parameterized SQL queries (SQL injection protection)
- Input validation on all forms
- Session-based authentication via Streamlit session state
- Admin role separation

## License

MIT — Built for hackathons and production demos.
