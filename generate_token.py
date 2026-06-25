"""
CLI to mint a signed token for testing (sketch).

  python generate_token.py --target acct-1 --minutes 60
"""
import argparse
import sys
import time

from token_crypto import sign


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--target", required=True)
    p.add_argument("--minutes", type=int, default=60)
    p.add_argument("--reason", default="")
    p.add_argument("--issuer", default="cli")
    a = p.parse_args()

    payload = {
        "target_ref": a.target,
        "until_ms":   int((time.time() + a.minutes * 60) * 1000),
        "reason":     a.reason,
        "issuer":     a.issuer,
    }
    sys.stdout.write(sign(payload) + "\n")


if __name__ == "__main__":
    main()
