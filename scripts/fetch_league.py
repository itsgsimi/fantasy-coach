#!/usr/bin/env python3
"""Smoke-test / cron entrypoint: print a league overview as JSON.

Works unauthenticated against public league keys for smoke-testing the
plumbing (no secrets needed), and against your private league once
scripts/bootstrap_auth.py has been run once.

    .venv/bin/python scripts/fetch_league.py 461.l.1000
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fantasycoach import auth, league as lg


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    _ = parser.add_argument("league_key", help="League key, e.g. 468.l.56789")
    args = parser.parse_args()

    sc = auth.get_session()
    if sc is None:
        print("note: running unauthenticated (public data only) - no token cache found", file=sys.stderr)

    league = lg.get_league(str(args.league_key), sc)
    summary = lg.overview(league)
    print(json.dumps(summary, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
