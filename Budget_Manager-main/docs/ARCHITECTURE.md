# SmartBudget AI — Architecture

```mermaid
flowchart TB
    subgraph Client["Client Layer"]
        Browser[Web Browser]
        StreamlitUI[Streamlit UI]
    end

    subgraph App["Application Layer"]
        AppMain[app.py - Router]
        Views[views/ - Page Modules]
        Components[components/ - UI + Charts]
        Auth[auth/ - Authentication]
    end

    subgraph Business["Business Layer"]
        Services[services/data.py - CRUD]
        ML[utils/ml.py - Predictions]
        Export[utils/export.py - PDF/Excel/CSV]
        Notify[utils/notifications.py]
        AI[AI Advisor - OpenAI/Claude/Rules]
    end

    subgraph Data["Data Layer"]
        DBModule[database/db.py]
        SQLite[(SQLite - smartbudget.db)]
    end

    subgraph External["External APIs"]
        OpenAI[OpenAI API]
        Claude[Anthropic Claude API]
    end

    Browser --> StreamlitUI
    StreamlitUI --> AppMain
    AppMain --> Auth
    AppMain --> Views
    Views --> Components
    Views --> Services
    Views --> ML
    Views --> Export
    Views --> Notify
    Views --> AI
    Auth --> DBModule
    Services --> DBModule
    Notify --> DBModule
    DBModule --> SQLite
    AI --> OpenAI
    AI --> Claude
```

## Layer Responsibilities

| Layer | Module | Purpose |
|-------|--------|---------|
| Presentation | `views/*.py` | Page rendering, forms, user interaction |
| Presentation | `components/ui.py` | Theming, metric cards, layout |
| Presentation | `components/charts.py` | Plotly visualizations |
| Security | `auth/auth.py` | Registration, login, password hashing |
| Security | `utils/validators.py` | Input validation |
| Business | `services/data.py` | All CRUD, aggregations, gamification |
| Intelligence | `utils/ml.py` | Expense/savings forecasting |
| Intelligence | `views/ai_advisor.py` | AI chat with context injection |
| Export | `utils/export.py` | PDF, Excel, CSV generation |
| Data | `database/schema.sql` | Schema definition |
| Data | `database/db.py` | Connection pooling, init |

## Data Flow — Dashboard

1. User authenticates → session stored in `st.session_state`
2. Dashboard view calls `get_dashboard_stats(user_id)`
3. Service layer queries income/expenses/budgets from SQLite
4. Health score computed via `financial_health_score()`
5. Charts rendered via Plotly with theme-aware styling
6. Budget exceeded alerts trigger notification creation

## Security Architecture

- **Password Storage**: PBKDF2-HMAC-SHA256, 260K iterations, unique salt per user
- **SQL Safety**: All queries use parameterized statements
- **Session**: Streamlit session state; no cookies exposed
- **Authorization**: Admin routes gated by `is_admin` flag
- **Validation**: Email, username, password strength, amount checks

## Scalability Notes

Current architecture uses SQLite for zero-config deployment (ideal for hackathons). For production scale:

- Replace SQLite with PostgreSQL
- Add Redis for session/cache
- Move AI calls to async background workers
- Deploy via Docker + cloud hosting
