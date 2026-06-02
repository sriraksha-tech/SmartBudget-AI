from __future__ import annotations

from datetime import date, timedelta

from .base import BankConnection, BankConnector, BankTransaction


class DemoBankConnector(BankConnector):
    """
    Demo-only connector:
    - No secrets
    - No network
    - Emits sample transactions suitable for import into Expenses
    """

    provider_name = "DemoBank"

    def connect(self, user_id: int) -> BankConnection:
        return BankConnection(provider=self.provider_name, connected=True, connected_at=date.today().isoformat(), message="Connected (demo).")

    def fetch_transactions(self, user_id: int, start: date | None = None, end: date | None = None) -> list[BankTransaction]:
        today = date.today()
        sample = [
            (today - timedelta(days=1), "SWIGGY ORDER #2193", 349.0, "Swiggy"),
            (today - timedelta(days=2), "UBER TRIP", 210.0, "Uber"),
            (today - timedelta(days=3), "NETFLIX.COM", 199.0, "Netflix"),
            (today - timedelta(days=5), "AMAZON PAY", 1299.0, "Amazon"),
            (today - timedelta(days=6), "ELECTRICITY BILL", 980.0, "Utility"),
            (today - timedelta(days=8), "PHARMACY", 320.0, "Pharmacy"),
        ]
        rows = [
            BankTransaction(
                posted_date=d.isoformat(),
                description=desc,
                amount=float(amt),
                merchant=merch,
                reference=None,
            )
            for d, desc, amt, merch in sample
        ]
        if start:
            rows = [r for r in rows if r.posted_date >= start.isoformat()]
        if end:
            rows = [r for r in rows if r.posted_date <= end.isoformat()]
        return rows

