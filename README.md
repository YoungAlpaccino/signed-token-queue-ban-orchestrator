# Signed-Token Queue Ban Orchestrator

> ## NOTE
> **The code in this repository is a demonstration of the architecture and is not a working service.**
> Token contents, signing material, downstream targets, and every business rule have been
> deliberately abstracted. Treat the files as a structural blueprint, not a deployable orchestrator.

---

## What this project demonstrates

A small backend that accepts **signed, time-limited "ban tokens"** and feeds them into a
queue of orchestration jobs. Two design ideas drive the whole thing:

1. **The token is the source of truth.** Anyone can call the endpoint, but only the holder of
   a token with a valid signature can actually act. The token carries its own expiry; we
   never trust a clock the caller controls.
2. **The queue is the safety net.** Inbound tokens are persisted into a queue table inside
   the same transaction as the decode, so a process restart never loses a request. A
   separate worker drains the queue at its own pace.

The structure is small but it lets you swap the producer (CLI, HTTP, gRPC) and the consumer
(direct API call, gRPC fan-out, webhook) independently.

## High-level diagram

```
   client ──► POST /token  (signed payload)
                 │
                 ▼
            decode + verify  ───► reject (bad sig / expired)
                 │
                 ▼
            insert into ban_queue   ◄── same transaction as the ack
                 │
                 ▼
         queue worker drains in FIFO order
                 │
                 ▼
         result_sender ──► downstream consumers
```

## Files in this showcase

| File | What it shows |
|------|---------------|
| `main.py`                  | FastAPI entrypoint, lifespan, single inbound endpoint. |
| `token_crypto.py`          | HMAC-SHA256 signing + verification helpers. |
| `simple_token.py`          | Pure-stdlib decoder; raises on bad sig / expired. |
| `generate_token.py`        | CLI to mint a fresh signed token for testing. |
| `process_token_queue.py`   | Long-lived worker that drains the queue table. |
| `result_sender.py`         | Pluggable consumer that ships a decision to downstream. |
| `models.py`                | Abstract queue + audit tables. |
| `schemas.py`               | Pydantic contracts. |
| `requirements.txt`         | Unpinned dependency surface. |
