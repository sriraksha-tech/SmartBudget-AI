from __future__ import annotations

from dataclasses import dataclass
from datetime import date


@dataclass
class BankTransaction:
    """
    A normalized transaction shape that any connector should emit.
    Amount is positive for debit (expense) in this project.
    """

    posted_date: str  # ISO date (YYYY-MM-DD)
    description: str
    amount: float
    merchant: str | None = None
    reference: str | None = None


@dataclass
class BankConnection:
    provider: str
    connected: bool
    connected_at: str | None = None
    message: str = ""


class BankConnector:
    provider_name: str = "GenericBank"

    def connect(self, user_id: int) -> BankConnection:  # pragma: no cover (UI-driven)
        raise NotImplementedError

    def disconnect(self, user_id: int) -> BankConnection:  # pragma: no cover (UI-driven)
        return BankConnection(provider=self.provider_name, connected=False, message="Disconnected.")

    def fetch_transactions(self, user_id: int, start: date | None = None, end: date | None = None) -> list[BankTransaction]:
        raise NotImplementedError

