#!/usr/bin/env sh
# Runs basedpyright at its strictest settings (typeCheckingMode "all" in pyrightconfig.json).
# Resolves the checker from the repo's venv first, then PATH, so it works no
# matter which shell or tool runs the commit.
# basedpyright exit codes: 0 = clean, 3 = warnings only (non-blocking), 1/2 = errors (blocks the commit).
set -u
REPO_ROOT="$(git rev-parse --show-toplevel)"

BIN="$REPO_ROOT/.venv/bin/basedpyright"
if [ ! -x "$BIN" ]; then
  BIN="basedpyright"
fi

if ! command -v "$BIN" >/dev/null 2>&1 && [ ! -x "$BIN" ]; then
  echo "pre-commit: basedpyright not found in $BIN or PATH; install with: .venv/bin/pip install -r requirements.txt" >&2
  exit 1
fi

"$BIN" --project "$REPO_ROOT"
rc=$?
if [ "$rc" -eq 0 ] || [ "$rc" -eq 3 ]; then
  exit 0
fi
exit "$rc"
