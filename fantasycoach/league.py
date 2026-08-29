"""League data layer: thin wrappers over yahoo_fantasy_api.

Everything here takes an optional session (`sc`): pass an authenticated
session (see fantasycoach/auth.py) for your private league, or None to read
public-league data without authentication.
"""
from __future__ import annotations

from typing import Protocol

from yahoo_oauth import OAuth2
import yahoo_fantasy_api as yfa


class LeagueLike(Protocol):
    """Duck-typed protocol covering yahoo_fantasy_api.League and test fakes."""

    def teams(self) -> dict[str, dict[str, object]]: ...
    def current_week(self) -> int: ...
    def edit_date(self) -> str: ...


def get_league(league_key: str, sc: OAuth2 | None = None) -> yfa.League:
    """Fetch a League object. league_key format: '<game_id>.l.<league_id>', e.g. '468.l.56789'."""
    return yfa.League(sc, league_key)


def overview(league: yfa.League) -> dict[str, object]:
    """Small summary dict useful for logging and cron output."""
    raw = league.yhandler.get(f"league/{league.league_id}")
    meta: dict[str, object] = raw["query"]["query"] if isinstance(raw, dict) and "query" in raw else raw
    teams = league.teams()
    return {
        "league_id": league.league_id,
        "name": meta.get("name"),
        "num_teams": len(teams),
        "current_week": league.current_week(),
        "edit_date": league.edit_date(),
        "teams": [
            {
                "team_key": key,
                "team_id": t.get("team_id"),
                "name": t.get("name"),
                "waiver_priority": t.get("waiver_priority"),
                "faab_balance": t.get("faab_balance"),
            }
            for key, t in teams.items()
        ],
    }


def my_teams(league: yfa.League) -> list[dict[str, object]]:
    """Teams in the league owned by the authenticated login (requires an authenticated session)."""
    teams = league.teams()
    return [
        {"team_key": key, "team_id": t.get("team_id"), "name": t.get("name")}
        for key, t in teams.items()
        if t.get("is_owned_by_current_login") == 1
    ]


def recent_transactions(league: yfa.League, count: int = 10) -> list[dict[str, object]]:
    """Recent adds/drops/waiver/trades across the league. Useful signal for
    what rivals are hoarding or panicking over."""
    return league.transactions(tran_types=["add", "drop", "waiver", "trade"], count=count)


def free_agents(league: yfa.League, position: str = "ALL") -> list[dict[str, object]]:
    """Available players at a position (or 'ALL')."""
    return league.free_agents(position)
