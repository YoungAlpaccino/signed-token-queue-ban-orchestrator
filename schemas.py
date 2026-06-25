"""
Pydantic contracts (sketch).
"""
from pydantic import BaseModel


class TokenSubmit(BaseModel):
    token: str


class SubmitAck(BaseModel):
    ok: bool
    id: int
