# Fantasy Coach — Personal Fantasy Football Assistant

A **private, single-user** command-line assistant that helps one person manage their
own Yahoo Fantasy Football league. Nothing here is public-facing, hosted, or commercial.

## What it does

- Authenticates via OAuth2 **as the sole user** (their own Yahoo account only).
- Reads that user's league data via the Yahoo Fantasy v2 API:
  league settings, teams & rosters, transactions, free-agent/waiver availability,
  scoreboard/matchups, and player stats.
- Combines that data with third-party news/injury information to produce
  **private recommendations** (lineups, waivers, trades).
- All recommendations are reviewed and executed **manually** by the user in the
  Yahoo UI — the tool performs no write operations.

## Data handling

- API data is used solely to generate output for the single authorized user.
- No data is stored beyond the user's own session/tokens, never shared,
  published, republished, cached for third parties, or used commercially.

## Usage scope

- Users: 1 (the owner/developer).
- Leagues: one private league the owner is a member of.
- Runs locally on the owner's personal machine (cron-scheduled read-only polls).

No public interface or redistribution of Yahoo data is involved at any point.
