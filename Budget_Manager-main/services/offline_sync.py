"""
Offline queue and sync for income/expense writes when there is no internet.
SQLite is always local; this queues writes that would need sync metadata and
replays them when connectivity returns.
"""

from __future__ import annotations

import json
import uuid
from typing import Any

from database.db import get_db
from utils.network import is_online
from utils.validators import sanitize_text, validate_amount

import services.data as data

_SYNC_TAG_PREFIX = "[sb_sync:"

OFFLINE_TX_DDL = """
CREATE TABLE IF NOT EXISTS offline_transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    type TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    client_uuid TEXT NOT NULL UNIQUE,
    cloud_synced INTEGER DEFAULT 0,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_offline_tx_user_synced ON offline_transactions(user_id, cloud_synced);
"""


def _tag_notes(notes: str, client_uuid: str) -> str:
    """Attach a sync tag for idempotent upsert/dedupe."""
    notes = notes or ""
    tag = f"{_SYNC_TAG_PREFIX}{client_uuid}]"
    if tag in notes:
        return notes
    if notes.strip():
        return f"{notes.strip()}  {tag}"
    return tag


def _already_applied(conn, table: str, user_id: int, client_uuid: str) -> bool:
    tag = f"%{_SYNC_TAG_PREFIX}{client_uuid}]%"
    if table == "income":
        row = conn.execute(
            "SELECT 1 FROM income WHERE user_id=? AND notes LIKE ? LIMIT 1",
            (user_id, tag),
        ).fetchone()
        return row is not None
    row = conn.execute(
        "SELECT 1 FROM expenses WHERE user_id=? AND notes LIKE ? LIMIT 1",
        (user_id, tag),
    ).fetchone()
    return row is not None

OFFLINE_QUEUE_DDL = """
CREATE TABLE IF NOT EXISTS offline_queue (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    operation TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    client_uuid TEXT NOT NULL UNIQUE,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    synced INTEGER DEFAULT 0,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_offline_queue_user_synced ON offline_queue(user_id, synced);
"""


def ensure_offline_tables() -> None:
    """Create offline queue table if missing (safe for existing databases)."""
    with get_db() as conn:
        conn.executescript(OFFLINE_QUEUE_DDL)
        conn.executescript(OFFLINE_TX_DDL)


def pending_count(user_id: int) -> int:
    ensure_offline_tables()
    with get_db() as conn:
        # Local-first: "pending" means cloud sync not yet confirmed.
        row = conn.execute(
            "SELECT COUNT(*) AS c FROM offline_transactions WHERE user_id=? AND cloud_synced=0",
            (user_id,),
        ).fetchone()
        return int(row["c"]) if row else 0


def _record_offline_tx(user_id: int, tx_type: str, payload: dict[str, Any], *, cloud_synced: int) -> None:
    """
    Record a local-first transaction. This is the canonical place for "pending sync".
    `client_uuid` is required and used for dedupe.
    """
    ensure_offline_tables()
    client_uuid = payload.get("client_uuid") or str(uuid.uuid4())
    payload["client_uuid"] = client_uuid
    with get_db() as conn:
        conn.execute(
            """INSERT OR IGNORE INTO offline_transactions (user_id, type, payload_json, client_uuid, cloud_synced)
               VALUES (?, ?, ?, ?, ?)""",
            (user_id, tx_type, json.dumps(payload), client_uuid, int(cloud_synced)),
        )


def _enqueue(user_id: int, operation: str, payload: dict[str, Any]) -> int:
    ensure_offline_tables()
    client_uuid = payload.get("client_uuid") or str(uuid.uuid4())
    payload["client_uuid"] = client_uuid
    with get_db() as conn:
        cur = conn.execute(
            """INSERT INTO offline_queue (user_id, operation, payload_json, client_uuid)
               VALUES (?, ?, ?, ?)""",
            (user_id, operation, json.dumps(payload), client_uuid),
        )
        return cur.lastrowid


def queue_income(
    user_id: int,
    source: str,
    category: str,
    amount: float,
    trans_date: str,
    notes: str = "",
) -> int:
    validate_amount(amount)
    client_uuid = str(uuid.uuid4())
    return _enqueue(
        user_id,
        "add_income",
        {
            "client_uuid": client_uuid,
            "source": sanitize_text(source, 100),
            "category": category,
            "amount": float(amount),
            "date": trans_date,
            "notes": sanitize_text(notes),
        },
    )


def queue_expense(
    user_id: int,
    category: str,
    amount: float,
    trans_date: str,
    notes: str = "",
) -> int:
    validate_amount(amount)
    client_uuid = str(uuid.uuid4())
    return _enqueue(
        user_id,
        "add_expense",
        {
            "client_uuid": client_uuid,
            "category": category,
            "amount": float(amount),
            "date": trans_date,
            "notes": sanitize_text(notes),
        },
    )


def safe_add_income(
    user_id: int,
    source: str,
    category: str,
    amount: float,
    trans_date: str,
    notes: str = "",
    *,
    force_offline: bool = False,
    effective_online: bool | None = None,
) -> tuple[int | None, bool]:
    """
    Add income immediately when online, else queue for sync.
    Returns (record_or_queue_id, queued_flag).
    """
    online_now = bool(effective_online) if effective_online is not None else is_online()
    if force_offline or not online_now:
        client_uuid = str(uuid.uuid4())
        tagged_notes = _tag_notes(sanitize_text(notes), client_uuid)
        # Local-first: save locally immediately (dashboard/history update instantly).
        data.add_income(user_id, source, category, amount, trans_date, tagged_notes)
        _record_offline_tx(
            user_id,
            "add_income",
            {
                "client_uuid": client_uuid,
                "source": sanitize_text(source, 100),
                "category": category,
                "amount": float(amount),
                "date": trans_date,
                "notes": tagged_notes,
            },
            cloud_synced=0,
        )
        return None, True
    rid = data.add_income(user_id, source, category, amount, trans_date, notes)
    _record_offline_tx(
        user_id,
        "add_income",
        {
            "client_uuid": str(uuid.uuid4()),
            "source": sanitize_text(source, 100),
            "category": category,
            "amount": float(amount),
            "date": trans_date,
            "notes": sanitize_text(notes),
        },
        cloud_synced=1,
    )
    return rid, False


def safe_add_expense(
    user_id: int,
    category: str,
    amount: float,
    trans_date: str,
    notes: str = "",
    *,
    force_offline: bool = False,
    effective_online: bool | None = None,
) -> tuple[int | None, bool]:
    online_now = bool(effective_online) if effective_online is not None else is_online()
    if force_offline or not online_now:
        client_uuid = str(uuid.uuid4())
        tagged_notes = _tag_notes(sanitize_text(notes), client_uuid)
        data.add_expense(user_id, category, amount, trans_date, tagged_notes)
        _record_offline_tx(
            user_id,
            "add_expense",
            {
                "client_uuid": client_uuid,
                "category": category,
                "amount": float(amount),
                "date": trans_date,
                "notes": tagged_notes,
            },
            cloud_synced=0,
        )
        return None, True
    rid = data.add_expense(user_id, category, amount, trans_date, notes)
    _record_offline_tx(
        user_id,
        "add_expense",
        {
            "client_uuid": str(uuid.uuid4()),
            "category": category,
            "amount": float(amount),
            "date": trans_date,
            "notes": sanitize_text(notes),
        },
        cloud_synced=1,
    )
    return rid, False


def safe_add_budget(
    user_id: int,
    category: str,
    amount: float,
    month: int,
    year: int,
    *,
    force_offline: bool = False,
    effective_online: bool | None = None,
) -> tuple[bool, bool]:
    """
    Local-first budget write.
    Returns (ok, cloud_pending_flag).
    """
    validate_amount(amount, "Budget")
    online_now = bool(effective_online) if effective_online is not None else is_online()
    data.add_budget(user_id, category, amount, month, year)
    _record_offline_tx(
        user_id,
        "add_budget",
        {"client_uuid": str(uuid.uuid4()), "category": category, "amount": float(amount), "month": int(month), "year": int(year)},
        cloud_synced=1 if (online_now and not force_offline) else 0,
    )
    return True, (force_offline or not online_now)


def sync_cloud_pending(user_id: int) -> int:
    """
    Silent background 'cloud sync' for demo/local-first mode.
    Since the app uses local SQLite as the source of truth, syncing here means:
    - Marking locally saved operations as cloud_synced=1 when we are online.
    - Keeping idempotency via client_uuid.
    """
    # 1) Sync legacy queue replays (if any exist)
    #    This keeps backwards compatibility with older queue rows.
    legacy_synced = sync_pending(user_id)

    # 2) Mark local-first transactions as cloud-synced
    ensure_offline_tables()
    with get_db() as conn:
        rows = conn.execute(
            "SELECT id FROM offline_transactions WHERE user_id=? AND cloud_synced=0 ORDER BY id ASC",
            (user_id,),
        ).fetchall()
        ids = [int(r["id"]) for r in rows]
        if ids:
            conn.executemany("UPDATE offline_transactions SET cloud_synced=1 WHERE id=?", [(i,) for i in ids])
        return int(legacy_synced) + len(ids)


def sync_pending(user_id: int) -> int:
    """
    Replay queued operations. One transaction per row to avoid partial batch rollback.
    Returns number of successfully synced items.
    """
    ensure_offline_tables()
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM offline_queue WHERE user_id=? AND synced=0 ORDER BY id ASC",
            (user_id,),
        ).fetchall()

    synced = 0
    for row in rows:
        payload = json.loads(row["payload_json"])
        op = row["operation"]
        client_uuid = payload.get("client_uuid") or row["client_uuid"]
        try:
            with get_db() as conn:
                locked = conn.execute(
                    "SELECT synced FROM offline_queue WHERE id=? AND user_id=?",
                    (row["id"], user_id),
                ).fetchone()
                if not locked or locked["synced"]:
                    continue
                if op == "add_income":
                    # If we already inserted locally while offline, just mark synced.
                    if not _already_applied(conn, "income", user_id, client_uuid):
                        conn.execute(
                            """INSERT INTO income (user_id, source, category, amount, date, notes)
                               VALUES (?, ?, ?, ?, ?, ?)""",
                            (
                                user_id,
                                payload["source"],
                                payload["category"],
                                payload["amount"],
                                payload["date"],
                                _tag_notes(payload.get("notes", ""), client_uuid),
                            ),
                        )
                elif op == "add_expense":
                    if not _already_applied(conn, "expenses", user_id, client_uuid):
                        conn.execute(
                            """INSERT INTO expenses (user_id, category, amount, date, notes)
                               VALUES (?, ?, ?, ?, ?)""",
                            (
                                user_id,
                                payload["category"],
                                payload["amount"],
                                payload["date"],
                                _tag_notes(payload.get("notes", ""), client_uuid),
                            ),
                        )
                else:
                    continue
                conn.execute(
                    "UPDATE offline_queue SET synced=1 WHERE id=? AND synced=0",
                    (row["id"],),
                )
            synced += 1
        except Exception:
            continue
    return synced


def get_pending_preview(user_id: int, limit: int = 20) -> list[dict[str, Any]]:
    ensure_offline_tables()
    with get_db() as conn:
        rows = conn.execute(
            """SELECT id, operation, payload_json, created_at FROM offline_queue
               WHERE user_id=? AND synced=0 ORDER BY id ASC LIMIT ?""",
            (user_id, limit),
        ).fetchall()
    out = []
    for r in rows:
        p = json.loads(r["payload_json"])
        out.append(
            {
                "id": r["id"],
                "operation": r["operation"],
                "amount": p.get("amount"),
                "date": p.get("date"),
                "label": p.get("source") or p.get("category", ""),
                "created_at": r["created_at"],
            }
        )
    return out
