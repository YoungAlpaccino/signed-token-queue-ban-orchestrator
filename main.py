"""
Ban orchestrator entrypoint (sketch).
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Depends, Body
from sqlalchemy.orm import Session

from database import init_db, get_db
from simple_token import decode_token, InvalidPayload, InvalidTokenFormat
from models import QueueEntry, AuditEntry
from schemas import TokenSubmit, SubmitAck

logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s %(name)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(title="ban-orchestrator-sketch", version="0.1.0", lifespan=lifespan)


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/token", response_model=SubmitAck)
def submit_token(body: TokenSubmit = Body(...), db: Session = Depends(get_db)):
    try:
        payload = decode_token(body.token)
    except InvalidTokenFormat:
        raise HTTPException(400, "malformed token")
    except InvalidPayload as e:
        raise HTTPException(401, str(e))

    row = QueueEntry(
        target_ref = payload["target_ref"],
        reason     = payload.get("reason", "")[:256],
        until_ms   = int(payload["until_ms"]),
        state      = "queued",
    )
    db.add(row)
    db.add(AuditEntry(actor=payload.get("issuer", "?"),
                      target_ref=payload["target_ref"],
                      action="accept"))
    db.commit()
    db.refresh(row)
    return SubmitAck(ok=True, id=row.id)
