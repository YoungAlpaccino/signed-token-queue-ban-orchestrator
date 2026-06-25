"""
SQLAlchemy engine + session factory (sketch).
"""
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base

DB_URL = os.getenv("DB_URL", "postgresql://demo:demo@localhost:5432/ban_orchestrator")
engine = create_engine(DB_URL, pool_pre_ping=True, pool_size=10, max_overflow=20)
SessionFactory = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    Base.metadata.create_all(bind=engine)


def get_db():
    s = SessionFactory()
    try:
        yield s
    finally:
        s.close()
