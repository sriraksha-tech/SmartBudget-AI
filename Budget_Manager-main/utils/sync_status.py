from __future__ import annotations

from dataclasses import dataclass

from services import offline_sync


@dataclass(frozen=True)
class SyncStatus:
    online: bool
    pending: int
    connection_label: str = "Auto Detect"

    @property
    def is_synced(self) -> bool:
        return self.online and self.pending == 0


def get_sync_status(session_state, user_id: int) -> SyncStatus:
    """
    Centralized status computation so all pages show consistent messaging.
    - online: comes from session_state (already rate-limited by refresh_connection_state)
    - pending: comes from offline_transactions (cloud_synced=0)
    """
    online = bool(getattr(session_state, "is_online", True))
    label = str(getattr(session_state, "connection_label", "Auto Detect"))
    pending = int(offline_sync.pending_count(user_id))
    return SyncStatus(online=online, pending=pending, connection_label=label)

