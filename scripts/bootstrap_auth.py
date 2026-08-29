#!/usr/bin/env python3
"""One-time interactive OAuth bootstrap against the Yahoo Fantasy API.

Run this manually (not from cron) once your Yahoo API app has been approved:

    cd ~/fantasy-coach
    .venv/bin/python scripts/bootstrap_auth.py

It prints an authorization URL; open it in your browser, approve the app,
then paste back the `code` query parameter from the localhost callback URL.
The token cache is written to .tokencache/oauth2.json (gitignored).
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dotenv import load_dotenv

from fantasycoach.auth import TOKEN_FILE, bootstrap


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    _ = parser.add_argument("--client-id", default=None, help="Overrides CLIENT_ID from environment/.env")
    _ = parser.add_argument("--client-secret", default=None, help="Overrides CLIENT_SECRET from environment/.env")
    _ = parser.add_argument("--callback-url", default="http://localhost:8080/callback")
    args = parser.parse_args()

    _ = load_dotenv()
    client_id = args.client_id or os.environ.get("CLIENT_ID", "")
    client_secret = args.client_secret or os.environ.get("CLIENT_SECRET", "")
    if not client_id or not client_secret:
        print("ERROR: CLIENT_ID and CLIENT_SECRET must be set (env, .env, or CLI flags).", file=sys.stderr)
        return 1

    sc = bootstrap(client_id, client_secret, args.callback_url)
    if not sc.token_is_valid():
        print("Bootstrap did not yield a valid token - check the pasted code was the full 'code' param.", file=sys.stderr)
        return 2

    print(f"Wrote token cache to {TOKEN_FILE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
