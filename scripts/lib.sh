# Shared helpers for demo scripts. Source this file; do not run it.
# shellcheck shell=bash

DEMO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# The application repository this demo kit drives. Override with APP_REPO=...
APP_REPO="${APP_REPO:-$DEMO_ROOT/../retail-store-sample-app}"
[ -d "$APP_REPO/.git" ] || { echo "App repo not found at $APP_REPO (set APP_REPO)" >&2; exit 1; }
APP_REPO="$(cd "$APP_REPO" && pwd)"
COMPOSE_DIR="$APP_REPO/src/app"
BASELINE_BRANCH="${BASELINE_BRANCH:-demo-baseline-v1}"
# Compose names the network after the project directory (src/app -> app).
E2E_NETWORK="${E2E_NETWORK:-app_default}"

# All git, yarn and nx commands run inside the app repo.
cd "$APP_REPO" || exit 1

# Load the toolchain pinned in the app's .mise.toml when mise is available, so
# scripts work in non-interactive shells without shell activation.
if command -v mise >/dev/null 2>&1; then
  eval "$(mise env -s bash 2>/dev/null)" || true
fi

info() { printf '\033[1;34m==>\033[0m %s\n' "$*"; }
ok()   { printf '\033[1;32m ok\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m !!\033[0m %s\n' "$*" >&2; }
die()  { printf '\033[1;31merr\033[0m %s\n' "$*" >&2; exit 1; }

compose() { docker compose --project-directory "$COMPOSE_DIR" "$@"; }

# Baseline SHA: explicit env var, else the tip of the baseline branch
# (local first, then origin).
baseline_sha() {
  if [ -n "${BASELINE_SHA:-}" ]; then echo "$BASELINE_SHA"; return; fi
  git rev-parse --verify -q "$BASELINE_BRANCH" \
    || git rev-parse --verify -q "origin/$BASELINE_BRANCH" \
    || die "Cannot resolve $BASELINE_BRANCH. Set BASELINE_SHA."
}

# owner/repo of origin, so gh never targets the upstream parent of a fork.
origin_repo() {
  git remote get-url origin | sed -E 's#(git@github.com:|https://github.com/)##; s#\.git$##'
}

# Path of a story file by ID, e.g. FEAT-01 ->
# issues/2-feature-development/retail-store-sample-app/FEAT-01.md
issue_file() {
  local f
  for f in "$DEMO_ROOT"/issues/*/*/"$1".md; do [ -f "$f" ] && { echo "$f"; return 0; }; done
  return 1
}

# App repo a story belongs to: the folder it sits in under its use case.
issue_repo() { basename "$(dirname "$1")"; }

# Local checkout of an app repo, next to this project.
repo_dir() { echo "$DEMO_ROOT/../$1"; }

# owner/repo of origin for a given local checkout.
origin_repo_of() {
  git -C "$1" remote get-url origin | sed -E 's#(git@github.com:|https://github.com/)##; s#\.git$##'
}

# Baseline SHA for a given local checkout.
baseline_sha_of() {
  if [ -n "${BASELINE_SHA:-}" ]; then echo "$BASELINE_SHA"; return; fi
  git -C "$1" rev-parse --verify -q "$BASELINE_BRANCH" \
    || git -C "$1" rev-parse --verify -q "origin/$BASELINE_BRANCH" \
    || die "Cannot resolve $BASELINE_BRANCH in $1. Set BASELINE_SHA."
}

ui_healthy() {
  [ "$(docker inspect -f '{{.State.Health.Status}}' "$(compose ps -q ui 2>/dev/null)" 2>/dev/null)" = "healthy" ]
}
