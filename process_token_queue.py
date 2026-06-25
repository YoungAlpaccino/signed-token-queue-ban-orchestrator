"""
Queue worker (sketch).

Drains the queue table in FIFO order. Uses SELECT ... FOR UPDATE SKIP LOCKED
so multiple worker replicas don't fight over the same rows.
"""
import logging
import time
from sqlalchemy import select

from database import SessionFactory
from models import QueueEntry, AuditEntry
from result_sender import dispatch

logger = logging.getLogger(__name__)
BATCH = 32


def run_forever():
    while True:
        try:
            n = _tick()
            if n == 0:
                time.sleep(1.0)
        except Exception:
            logger.exception("worker tick failed")
            time.sleep(5.0)


def _tick() -> int:
    with SessionFactory() as db:
        rows = db.execute(
            select(QueueEntry).where(QueueEntry.state == "queued")
            .order_by(QueueEntry.id).limit(BATCH).with_for_update(skip_locked=True)
        ).scalars().all()
        for r in rows:
            r.state = "claimed"
        db.commit()

        for r in rows:
            ok, info = dispatch(target_ref=r.target_ref,
                                until_ms=r.until_ms, reason=r.reason)
            r.state = "done" if ok else "failed"
            db.add(AuditEntry(actor="worker", target_ref=r.target_ref,
                              action="dispatch" if ok else "dispatch_failed",
                              detail=info[:256] if info else None))
        db.commit()
        return len(rows)


if __name__ == "__main__":
    run_forever()
