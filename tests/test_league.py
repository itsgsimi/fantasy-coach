"""Tests for the league wrapper with fake league objects (no network)."""
from fantasycoach import league as lg


class FakeYHandler:
    def __init__(self, payload):
        self.payload = payload

    def get(self, url):
        return self.payload


class FakeLeague:
    """Imitates the parts of yahoo_fantasy_api.League that overview() touches."""

    def __init__(self, meta, teams=None):
        self.league_id = "468.l.12345"
        self.yhandler = FakeYHandler(meta)
        self._teams = teams or {
            "468.l.12345.t.1": {"team_id": "1", "name": "Team A", "is_owned_by_current_login": 1, "waiver_priority": 2, "faab_balance": "500.0"},
            "468.l.12345.t.2": {"team_id": "2", "name": "Team B", "is_owned_by_current_login": 0, "waiver_priority": 1, "faab_balance": "400.0"},
        }

    def teams(self):
        return self._teams

    def current_week(self):
        return 7

    def edit_date(self):
        return "2026-09-05"


def test_overview_parses_wrapped_query_shape():
    meta = {"query": {"query": {"name": "Test League", "game_code": "nfl"}}}
    summary = lg.overview(FakeLeague(meta))
    assert summary["league_id"] == "468.l.12345"
    assert summary["name"] == "Test League"
    assert summary["num_teams"] == 2
    assert summary["current_week"] == 7
    assert summary["edit_date"] == "2026-09-05"
    keys = [t["team_key"] for t in summary["teams"]]
    assert keys == ["468.l.12345.t.1", "468.l.12345.t.2"]
    assert summary["teams"][0]["faab_balance"] == "500.0"


def test_overview_handles_plain_meta_shape():
    meta = {"name": "Plain League", "game_code": "nfl"}
    summary = lg.overview(FakeLeague(meta))
    assert summary["name"] == "Plain League"


def test_my_teams_only_returns_owned_teams():
    teams = lg.my_teams(FakeLeague({}))
    assert [t["team_key"] for t in teams] == ["468.l.12345.t.1"]


def test_recent_transactions_passes_through():
    class TransactionsLeague(FakeLeague):
        def transactions(self, tran_types, count):
            assert tran_types == ["add", "drop", "waiver", "trade"]
            assert count == 5
            return [{"type": "add", "player_code": 404}]

    assert lg.recent_transactions(TransactionsLeague({}), count=5) == [{"type": "add", "player_code": 404}]


def test_free_agents_passes_through():
    class FreeAgentLeague(FakeLeague):
        def free_agents(self, position):
            assert position == "TE"
            return [{"name": "Some TE", "status": "FA"}]

    assert lg.free_agents(FreeAgentLeague({}), "TE") == [{"name": "Some TE", "status": "FA"}]
