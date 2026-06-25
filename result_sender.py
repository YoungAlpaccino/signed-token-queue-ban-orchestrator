"""
Pluggable downstream dispatcher (sketch).

The real impl posts to whatever takes action — webhook, gRPC call,
internal queue, etc. The shape here is just `dispatch(...) -> (ok, info)`
so the worker doesn't care.
"""
from typing import Tuple


def dispatch(*, target_ref: str, until_ms: int, reason: str) -> Tuple[bool, str | None]:
    """Stub: real impl forwards the decision to whatever needs to act on it."""
    return True, None
