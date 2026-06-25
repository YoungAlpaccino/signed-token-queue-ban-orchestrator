"""
Pure-stdlib decoder for inbound tokens (sketch).

Raises InvalidTokenFormat for malformed strings and InvalidPayload for
anything that decodes but is semantically wrong (expired, missing field,
bad signature).
"""
import time
from token_crypto import verify


class InvalidTokenFormat(Exception): ...
class InvalidPayload(Exception): ...


REQUIRED_FIELDS = ("target_ref", "until_ms")


def decode_token(token: str) -> dict:
    try:
        payload = verify(token)
    except ValueError as e:
        if "malformed" in str(e):
            raise InvalidTokenFormat(str(e))
        raise InvalidPayload(str(e))

    for f in REQUIRED_FIELDS:
        if f not in payload:
            raise InvalidPayload(f"missing field: {f}")

    if int(payload["until_ms"]) <= int(time.time() * 1000):
        raise InvalidPayload("token expired")

    return payload
