# SmartBudget AI — Entity Relationship Diagram

```mermaid
erDiagram
    users ||--o{ income : has
    users ||--o{ expenses : has
    users ||--o{ budgets : sets
    users ||--o{ goals : creates
    users ||--o{ investments : owns
    users ||--o{ loans : manages
    users ||--o{ reminders : tracks
    users ||--o{ reports : generates
    users ||--o{ notifications : receives
    users ||--o{ achievements : earns
    users ||--|| user_streaks : maintains
    users ||--o{ ai_chat_history : chats

    users {
        int id PK
        string username UK
        string email UK
        string password_hash
        string full_name
        string currency
        string theme
        int is_admin
        int financial_score
        datetime created_at
    }

    income {
        int id PK
        int user_id FK
        string source
        string category
        float amount
        date date
        string notes
    }

    expenses {
        int id PK
        int user_id FK
        string category
        float amount
        date date
        string notes
    }

    budgets {
        int id PK
        int user_id FK
        string category
        float amount
        int month
        int year
    }

    goals {
        int id PK
        int user_id FK
        string name
        float target_amount
        float current_amount
        date deadline
        int completed
    }

    investments {
        int id PK
        int user_id FK
        string inv_type
        string name
        float quantity
        float buy_price
        float current_price
        float sip_amount
    }

    loans {
        int id PK
        int user_id FK
        string name
        float principal
        float interest_rate
        int tenure_months
        float emi
        float outstanding
    }

    reminders {
        int id PK
        int user_id FK
        string title
        float amount
        date due_date
        int is_recurring
        int paid
    }
```

## Relationships

| Parent | Child | Relationship | On Delete |
|--------|-------|--------------|-----------|
| users | income | 1:N | CASCADE |
| users | expenses | 1:N | CASCADE |
| users | budgets | 1:N | CASCADE |
| users | goals | 1:N | CASCADE |
| users | investments | 1:N | CASCADE |
| users | loans | 1:N | CASCADE |
| users | reminders | 1:N | CASCADE |
| users | notifications | 1:N | CASCADE |
| users | achievements | 1:N | CASCADE |
| users | user_streaks | 1:1 | CASCADE |

## Indexes

- `idx_income_user_date` — Fast monthly income queries
- `idx_expenses_user_date` — Fast expense analytics
- `idx_budgets_user_period` — Budget utilization lookups
- `idx_notifications_user` — Unread notification counts
- `idx_reminders_user_due` — Bill due date alerts
