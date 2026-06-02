# Database Schema Reference

Database file: `smartbudget.db` (auto-created on first run)

## Tables Overview

| Table | Records | Description |
|-------|---------|-------------|
| `users` | User accounts | Auth, preferences, financial score |
| `income` | Income entries | Source, category, amount, date |
| `expenses` | Expense entries | Category, amount, date, notes |
| `budgets` | Monthly budgets | Per-category limits by month/year |
| `goals` | Savings goals | Target, progress, deadline |
| `investments` | Portfolio holdings | Stocks, MF, crypto, SIP |
| `loans` | Loan accounts | EMI, outstanding, due dates |
| `reminders` | Bills & reminders | Due dates, recurring support |
| `reports` | Report history | Saved report metadata |
| `notifications` | User alerts | Budget, bill, goal alerts |
| `achievements` | Badges earned | Gamification rewards |
| `user_streaks` | Activity streaks | Daily login tracking |
| `ai_chat_history` | AI conversations | Chat message log |

## Foreign Key Constraints

All child tables reference `users(id) ON DELETE CASCADE`.

## Unique Constraints

- `users.username` — Unique
- `users.email` — Unique
- `budgets(user_id, category, month, year)` — One budget per category per month
- `achievements(user_id, badge_name)` — One badge per user

## Full SQL

See [`database/schema.sql`](../database/schema.sql) for complete DDL with indexes.
