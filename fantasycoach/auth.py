"""OAuth2 plumbing for the Yahoo Fantasy API.

First run (interactive): run scripts/bootstrap_auth.py once with your
CLIENT_ID/CLIENT_SECRET in .env. That launches the authorization-code flow:
you open the printed authorization URL in your browser, approve the app,
then paste back the `code` query parameter from the localhost callback URL.

After bootstrap, every later run (cron jobs, scripts, this module) calls
`get_session()` which reloads the cached token file and transparently refreshes
the access token using the stored refresh token. No browser is involved after
the one-time bootstrap.
"""
from __future__ import annotations

import json
from pathlib import Path

from yahoo_oauth import OAuth2

REPO_ROOT = Path(__file__).resolve().parents[1]
TOKEN_FILE = REPO_ROOT / ".tokencache" / "oauth2.json"

# Keys yahoo_oauth's from_file loader looks for on the loaded dict.
_REQUIRED_KEYS: tuple[str, ...] = (
    "consumer_key",
    "consumer_secret",
    "access_token",
    "token_type",
    "refresh_token",
    "token_time",
)


def bootstrap(client_id: str, client_secret: str, callback_uri: str = "http://localhost:8080/callback") -> OAuth2:
    """Run the interactive authorization-code flow and persist the token cache.

    Note: yahoo_oauth executes the interactive code exchange *inside* the
    OAuth2 constructor when no cached tokens are present, so this call blocks
    on an input() prompt until the code is pasted.
    """
    sc = OAuth2(client_id, client_secret, callback_uri=callback_uri, browser_callback=False, store_file=False)
    data: dict[str, object] = {key: getattr(sc, key) for key in _REQUIRED_KEYS}
    _ = TOKEN_FILE.parent.mkdir(parents=True, exist_ok=True)
    _ = TOKEN_FILE.write_text(json.dumps(data, indent=4, sort_keys=True))
    return sc


def get_session() -> OAuth2 | None:
    """Return an authenticated session, or None if bootstrap hasn't run yet.

    Tokens are refreshed automatically by yahoo_oauth on construction when the
    cached access token has expired (~59 minutes), so cron jobs can run
    unattended once bootstrap has been done once.
    """
    if not TOKEN_FILE.exists():
        return None
    return OAuth2(None, None, from_file=str(TOKEN_FILE))
