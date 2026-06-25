"""
Abstract tables (sketch).
"""
from datetime import datetime
from sqlalchemy import (
    Column, BigInteger, String, DateTime, Integer, Index,
)
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class QueueEntry(Base):
    __tablename__ = "ban_queue"
    id          = Column(BigInteger, primary_key=True)
    target_ref  = Column(String(64), index=True)
    reason      = Column(String(256))
    until_ms    = Column(BigInteger)
    state       = Column(String(16), index=True)   # queued|claimed|done|failed
    queued_at   = Column(DateTime, default=datetime.utcnow, index=True)

    __table_args__ = (
        Index("ix_ban_queue_state_queued", "state", "queued_at"),
    )


class AuditEntry(Base):
    __tablename__ = "audit"
    id          = Column(BigInteger, primary_key=True)
    actor       = Column(String(64), index=True)
    target_ref  = Column(String(64), index=True)
    action      = Column(String(32), index=True)
    detail      = Column(String(256), nullable=True)
    at          = Column(DateTime, default=datetime.utcnow, index=True)
