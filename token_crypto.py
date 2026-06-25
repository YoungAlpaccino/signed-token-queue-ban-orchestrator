"""
HMAC-SHA256 sign / verify helpers (sketch).

The token wire format is `base64(json(payload)).base64(sig)`. The signing
key is a server-side secret that never leaves the issuer.
"""
import base64
import hashlib
import hmac
import json
import os


def _sign_bytes(secret: bytes, msg: bytes) -> bytes:
    return hmac.new(secret, msg, hashlib.sha256).digest()


def sign(payload: dict, secret: str | None = None) -> str:
    secret = (secret or os.getenv("TOKEN_SECRET", "replace-me")).encode()
    body = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode()
    sig  = _sign_bytes(secret, body)
    return f"{_b64(body)}.{_b64(sig)}"


def verify(token: str, secret: str | None = None) -> dict:
    secret = (secret or os.getenv("TOKEN_SECRET", "replace-me")).encode()
    try:
        body_b64, sig_b64 = token.split(".")
    except ValueError:
        raise ValueError("malformed token")
    body = _unb64(body_b64)
    sig  = _unb64(sig_b64)
    expected = _sign_bytes(secret, body)
    if not hmac.compare_digest(expected, sig):
        raise ValueError("bad signature")
    return json.loads(body)


def _b64(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def _unb64(s: str) -> bytes:
    pad = "=" * (-len(s) % 4)
    return base64.urlsafe_b64decode(s + pad)
