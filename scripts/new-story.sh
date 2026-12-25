#!/usr/bin/env bash
# Create a story branch from the frozen baseline.
#   new-story.sh FEAT-01          -> branch demo/feat-01 at the baseline SHA
#   new-story.sh FEAT-01 --push   -> also push it to origin
set -euo pipefail
source "$(dirname "$0")/lib.sh"

id="${1:-}"; [ -n "$id" ] || die "Usage: new-story.sh <STORY-ID> [--push]"
story="$(issue_file "$id")" || die "No story file for $id under $DEMO_ROOT/issues/"
APP_REPO="$(cd "$(repo_dir "$(issue_repo "$story")")" && pwd)"
cd "$APP_REPO"
[ -z "$(git status --porcelain)" ] || die "Working tree has uncommitted changes; commit or stash first."

branch="demo/$(echo "$id" | tr '[:upper:]' '[:lower:]')"
sha="$(baseline_sha_of "$APP_REPO")"
git show-ref --verify -q "refs/heads/$branch" && die "Branch $branch already exists."

git switch -c "$branch" "$sha"
ok "Created $branch at baseline $sha in $APP_REPO"
if [ "${2:-}" = "--push" ]; then
  git push -u origin "$branch"
fi
