"""Tests for fantasycoach.auth using a fake OAuth2 session (no network, no secrets)."""
import json

import pytest

from fantasycoach import auth


class FakeOAuth:
    """Stands in for yahoo_oauth.OAuth2 without network or interactive prompts."""

    def __init__(self, consumer_key, consumer_secret, **kwargs):
        if kwargs.get("from_file"):
            data = json.loads(open(kwargs["from_file"]).read())
            self.__dict__.update(data)
        else:
            self.consumer_key = consumer_key
            self.consumer_secret = consumer_secret
            self.access_token = "fake-access-token"
            self.token_type = "bearer"
            self.refresh_token = "fake-refresh-token"
            self.token_time = 0.0

    def token_is_valid(self):
        return True


@pytest.fixture()
def token_file(tmp_path, monkeypatch):
    path = tmp_path / "oauth2.json"
    monkeypatch.setattr(auth, "TOKEN_FILE", path)
    monkeypatch.setattr(auth, "OAuth2", FakeOAuth)
    return path


def test_get_session_returns_none_without_token_file(token_file):
    assert auth.get_session() is None


def test_get_session_uses_cached_token_file(token_file):
    token_file.write_text(json.dumps({k: f"fake-{k}" for k in auth._REQUIRED_KEYS}))
    sc = auth.get_session()
    assert isinstance(sc, FakeOAuth)
    assert sc.consumer_key == "fake-consumer_key"


def test_bootstrap_writes_token_cache_with_required_keys(token_file):
    sc = auth.bootstrap("my-client-id", "my-client-secret")
    assert isinstance(sc, FakeOAuth)
    assert token_file.exists()
    data = json.loads(token_file.read_text())
    assert set(data) == set(auth._REQUIRED_KEYS)
    assert data["consumer_key"] == "my-client-id"
    assert data["consumer_secret"] == "my-client-secret"
