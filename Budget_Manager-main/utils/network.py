"""
Network connectivity detection for offline mode.

Why HTTP check?
- TCP to public DNS (53) is often blocked on corporate/Wi‑Fi networks, causing false "offline".
- A small HTTPS request to a known endpoint is more reliable for "internet works".

We still keep a socket fallback for environments where HTTP is restricted.
"""

from __future__ import annotations

import socket
import time
import urllib.request
from typing import Iterable, Literal, Tuple

# Reliable public DNS endpoints for reachability checks
_DEFAULT_HOSTS: tuple[tuple[str, int], ...] = (
    ("8.8.8.8", 53),
    ("1.1.1.1", 53),
)

_DEFAULT_HTTP_URLS: tuple[str, ...] = (
    # Fast no-content endpoints
    "https://www.gstatic.com/generate_204",
    "https://www.google.com/generate_204",
)


def is_online_http(timeout: float = 2.0, urls: Iterable[str] | None = None) -> bool:
    targets = list(urls) if urls is not None else list(_DEFAULT_HTTP_URLS)
    for url in targets:
        try:
            req = urllib.request.Request(
                url,
                headers={
                    "User-Agent": "SmartBudgetAI/1.0",
                    "Cache-Control": "no-cache",
                },
                method="GET",
            )
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                # generate_204 returns 204; accept any 2xx/3xx as “online”
                return 200 <= int(getattr(resp, "status", 204)) < 400
        except Exception:
            continue
    return False


def is_online_socket(timeout: float = 1.5, hosts: Iterable[tuple[str, int]] | None = None) -> bool:
    """Return True if any host accepts a TCP connection within timeout seconds."""
    targets = list(hosts) if hosts is not None else list(_DEFAULT_HOSTS)
    for host, port in targets:
        try:
            with socket.create_connection((host, port), timeout=timeout):
                return True
        except OSError:
            continue
    return False


def is_online(timeout: float = 2.0) -> bool:
    """Reliable online check: HTTP first, socket fallback."""
    return is_online_http(timeout=timeout) or is_online_socket(timeout=max(1.0, timeout - 0.5))


ConnectionMode = Literal["auto", "online", "offline"]


def compute_connection(session_state) -> Tuple[bool, str]:
    """
    Returns (effective_online, mode_label).
    mode_label is one of: Auto Detect / Forced Online / Forced Offline.
    """
    mode: ConnectionMode = getattr(session_state, "connection_mode", "auto")
    if mode == "online":
        return True, "Forced Online"
    if mode == "offline":
        return False, "Forced Offline"
    return is_online(), "Auto Detect"


def refresh_connection_state(session_state, min_interval_s: float = 5.0) -> bool:
    """
    Update session_state effective connection flags and detect offline → online transition.
    The actual network check is rate-limited to avoid UI lag.
    """
    if not hasattr(session_state, "connection_mode"):
        session_state.connection_mode = "auto"
    if not hasattr(session_state, "is_online"):
        session_state.is_online = True
    if not hasattr(session_state, "was_offline"):
        session_state.was_offline = False
    if not hasattr(session_state, "last_net_check_ts"):
        session_state.last_net_check_ts = 0.0
    if not hasattr(session_state, "connection_label"):
        session_state.connection_label = "Auto Detect"

    now = time.time()
    previously_online = session_state.is_online

    # For forced modes, apply immediately. For auto, re-check at most every min_interval_s.
    mode: ConnectionMode = session_state.connection_mode
    if mode in ("online", "offline"):
        online, label = compute_connection(session_state)
    else:
        if (now - float(session_state.last_net_check_ts)) < float(min_interval_s):
            online = bool(session_state.is_online)
            label = "Auto Detect"
        else:
            online, label = compute_connection(session_state)
            session_state.last_net_check_ts = now

    session_state.connection_label = label

    if not online:
        session_state.was_offline = True
    elif session_state.was_offline and online:
        session_state.trigger_sync = True
        session_state.was_offline = False

    session_state.is_online = online
    session_state.just_came_online = previously_online is False and online is True
    return online
