#!/usr/bin/env bash
# Create GitHub issues in each app fork from issues/<use-case>/<repo>/*.md.
#
#   create-issues.sh                    dry run: show what would be created
#   create-issues.sh --apply            create all missing issues
#   create-issues.sh --apply FEAT-01 QA-02   create only these
#
# Fills {{BASELINE_SHA}}, creates labels if needed, and skips any issue whose
# title already exists. Each story goes to the repo named by its folder, always
# that checkout's origin (your fork), never upstream.
set -euo pipefail
source "$(dirname "$0")/lib.sh"

apply=0
if [ "${1:-}" = "--apply" ]; then apply=1; shift; fi
ids=("$@")

command -v gh >/dev/null || die "Install the GitHub CLI: brew install gh"
[ "$apply" -eq 1 ] || warn "Dry run. Re-run with --apply to create issues."
if [ "$apply" -eq 1 ]; then
  gh auth status >/dev/null 2>&1 || die "Run: gh auth login"
fi
files=()
if [ ${#ids[@]} -gt 0 ]; then
  for id in "${ids[@]}"; do files+=("$(issue_file "$id" || die "No story file for $id")"); done
else
  for f in "$DEMO_ROOT"/issues/*/*/*.md; do files+=("$f"); done
fi

declare_repo_state() {
  local app="$1" dir
  dir="$(repo_dir "$app")"
  [ -d "$dir/.git" ] || die "No local checkout of $app at $dir"
  repo="$(origin_repo_of "$dir")"
  sha="$(baseline_sha_of "$dir")"
  info "Repository: $repo   Baseline: $sha"
  existing=""
  if [ "$apply" -eq 1 ]; then
    existing="$(gh issue list --repo "$repo" --state all --limit 500 --json title --jq '.[].title')"
    for l in demo feat mod sec qa sre cve needs-cloud-env; do
      gh label create "$l" --repo "$repo" --force >/dev/null 2>&1 || true
    done
  fi
}

current=""
for f in "${files[@]}"; do
  [ -f "$f" ] || die "Missing $f"
  app="$(issue_repo "$f")"
  if [ "$app" != "$current" ]; then declare_repo_state "$app"; current="$app"; fi
  title="$(sed -n 's/^title: "\(.*\)"$/\1/p' "$f")"
  labels="$(sed -n 's/^labels: //p' "$f")"
  body="$(awk 'BEGIN{n=0} /^---$/{n++; next} n>=2' "$f" | sed "s/{{BASELINE_SHA}}/$sha/g")"
  if printf '%s\n' "$existing" | grep -Fxq "$title"; then
    ok "exists: $title"; continue
  fi
  if [ "$apply" -eq 1 ]; then
    url="$(gh issue create --repo "$repo" --title "$title" --label "$labels" --body "$body")"
    ok "created: $title -> $url"
  else
    echo "  would create in $repo: $title  [$labels]"
  fi
done
