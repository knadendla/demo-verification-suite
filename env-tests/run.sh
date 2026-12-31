#!/usr/bin/env bash
# Runs the environment tests for one app against a deployed environment.
#
# Usage: run.sh --repo <app> --url <APP_URL> [--components all|<c1,c2,...>] [--types both|ui|api]
#
#   --repo        folder under env-tests: retail-store-sample-app, microservices-demo, opentelemetry-demo
#   --url         base URL of the environment (Torque app_url output, or a local stack)
#   --components  "all" (default) runs every folder; otherwise the changed components, mapped to
#                 test folders through <repo>/tests-map.txt. _smoke always runs.
#   --types       which Playwright projects to run (default both)
#
# Results go to $RESULTS_DIR (default env-tests/results): html/, junit.xml, results.json, summary.md.

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo="" url="" components="all" types="both"
while [ $# -gt 0 ]; do
  case "$1" in
    --repo) repo="$2"; shift 2 ;;
    --url) url="$2"; shift 2 ;;
    --components) components="$2"; shift 2 ;;
    --types) types="$2"; shift 2 ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
done
[ -n "$repo" ] && [ -n "$url" ] || { echo "usage: run.sh --repo <app> --url <APP_URL> [--components ...] [--types ...]" >&2; exit 2; }
[ -d "$here/$repo" ] || { echo "no tests for repo '$repo' in $here" >&2; exit 2; }

dirs=("$repo/_smoke")
if [ "$components" = "all" ]; then
  dirs=("$repo")
else
  IFS=',' read -r -a changed <<< "$components"
  for component in "${changed[@]}"; do
    [ -z "$component" ] && continue
    mapped=""
    if [ -f "$here/$repo/tests-map.txt" ]; then
      # Lines look like "<component>: <folder> [<folder> ...]"; comments start with #.
      mapped=$(sed -n "s/^${component}:[[:space:]]*//p" "$here/$repo/tests-map.txt" | head -1)
    fi
    if [ -n "$mapped" ]; then
      for folder in $mapped; do dirs+=("$repo/$folder"); done
    elif [ -d "$here/$repo/$component" ]; then
      dirs+=("$repo/$component")
    else
      echo "no tests mapped for '$component'; running the full $repo suite" >&2
      dirs=("$repo")
      break
    fi
  done
fi
unique=()
while IFS= read -r dir; do unique+=("$dir"); done < <(printf '%s\n' "${dirs[@]}" | sort -u)
dirs=("${unique[@]}")

projects=()
case "$types" in
  both) projects=(--project api --project ui) ;;
  ui) projects=(--project ui) ;;
  api) projects=(--project api) ;;
  *) echo "--types must be both, ui or api" >&2; exit 2 ;;
esac

export APP_URL="${url%/}"
export RESULTS_DIR="${RESULTS_DIR:-$here/results}"
mkdir -p "$RESULTS_DIR"

echo "Testing $APP_URL"
echo "Folders: ${dirs[*]}"
echo "Projects: ${projects[*]}"

cd "$here"
# Playwright reads each folder as a pattern matched against a test file's absolute path. A bare
# "retail-store-sample-app" also matches the checkout itself when it lives under a folder of that name
# (GitHub's /home/runner/work/retail-store-sample-app/...), which ran every app's tests; anchor each
# folder at this directory instead.
filters=()
for dir in "${dirs[@]}"; do filters+=("$here/$dir/"); done
status=0
npx playwright test "${filters[@]}" "${projects[@]}" || status=$?

if [ -f "$RESULTS_DIR/results.json" ]; then
  node -e '
    const r = require(process.argv[1]);
    const s = r.stats || {};
    const lines = [
      `| Repo | Folders | Passed | Failed | Flaky | Skipped |`,
      `| --- | --- | --- | --- | --- | --- |`,
      `| ${process.argv[2]} | ${process.argv[3]} | ${s.expected ?? 0} | ${s.unexpected ?? 0} | ${s.flaky ?? 0} | ${s.skipped ?? 0} |`,
    ];
    require("fs").writeFileSync(process.argv[4], lines.join("\n") + "\n");
  ' "$RESULTS_DIR/results.json" "$repo" "${dirs[*]}" "$RESULTS_DIR/summary.md"
  cat "$RESULTS_DIR/summary.md"
fi
exit "$status"
