#!/usr/bin/env bash
# Run unit, integration and end-to-end tests and save evidence.
#
#   test-all.sh [--skip unit|integration|e2e]... [--label NAME]
#
# Writes evidence/<timestamp>-<label>/ with one log per suite and a
# summary.md to paste into the PR or the GitHub Project. Runs every suite even
# if an earlier one fails; exits non-zero if any suite failed.
# Starts the stack for e2e if the UI is not already healthy.
set -uo pipefail
source "$(dirname "$0")/lib.sh"

skip=" "
label="$(git branch --show-current | tr '/' '-')"
while [ $# -gt 0 ]; do
  case "$1" in
    --skip)  skip="$skip$2 "; shift 2 ;;
    --label) label="$2"; shift 2 ;;
    -h|--help) sed -n '2,10p' "$0"; exit 0 ;;
    *) die "Unknown option: $1" ;;
  esac
done

run_dir="$DEMO_ROOT/evidence/$(date +%Y%m%d-%H%M%S)-$label"
mkdir -p "$run_dir"
results=""
overall=0

record() { # suite, status, detail
  results="$results| $1 | $2 | $3 |"$'\n'
  [ "$2" = "FAIL" ] && overall=1
  return 0
}

run_suite() { # name, log, command...
  local name="$1" log="$2"; shift 2
  case "$skip" in *" $name "*) record "$name" "Not run" "skipped by --skip"; return ;; esac
  info "Running $name tests (log: ${log#"$DEMO_ROOT"/})"
  if "$@" >"$log" 2>&1; then record "$name" "PASS" "$(summarize "$name" "$log")"
  else record "$name" "FAIL" "see ${log##*/}"; warn "$name failed"; fi
}

# One-line pass counts pulled from each tool's output.
summarize() {
  local clean
  clean="$(sed 's/\x1b\[[0-9;]*m//g' "$2")"
  case "$1" in
    # Cypress totals row ends with: tests passing failing pending skipped
    e2e) echo "$clean" | grep -E 'All specs passed|failed \(' | tail -1 \
           | awk '{n=NF; for(i=n-4;i<=n;i++) if($i=="-") $i=0;
                   printf "%s passed, %s failed, %s pending of %s tests", $(n-3), $(n-2), $(n-1), $(n-4)}' ;;
    *)   echo "$clean" | grep -E 'Successfully ran target' | tail -1 | sed 's/^ *NX *//' ;;
  esac
}

run_suite unit        "$run_dir/unit.log" \
  yarn nx run-many -t test --projects=tag:service --skip-nx-cache --outputStyle=static
run_suite integration "$run_dir/integration.log" \
  yarn nx run-many -t test:integration --projects=tag:service --skip-nx-cache --outputStyle=static

case "$skip" in *" e2e "*) ;; *)
  if ! ui_healthy; then
    info "Stack not running; starting it for e2e"
    "$DEMO_ROOT/scripts/up.sh" >"$run_dir/stack-up.log" 2>&1 || warn "stack failed to start (see stack-up.log)"
  fi
  compose ps --format 'table {{.Service}}\t{{.Status}}' >"$run_dir/stack-status.txt" 2>&1
;; esac
run_suite e2e "$run_dir/e2e.log" \
  bash "$APP_REPO/src/e2e/scripts/run-docker.sh" --network "$E2E_NETWORK" 'http://ui:8080'

{
  echo "# Test evidence: $label"
  echo
  echo "App repo: \`$(origin_repo)\`"
  echo
  echo "| Field | Value |"
  echo "|---|---|"
  echo "| Date | $(date '+%Y-%m-%d %H:%M %Z') |"
  echo "| Branch | \`$(git branch --show-current)\` |"
  echo "| Commit | \`$(git rev-parse HEAD)\` |"
  echo "| Baseline | \`$(baseline_sha 2>/dev/null)\` |"
  echo "| Working tree | $( [ -z "$(git status --porcelain)" ] && echo clean || echo '**uncommitted changes**') |"
  echo "| Host | $(uname -sm) |"
  echo "| Toolchain | $(go version 2>/dev/null | awk '{print $3}'), java $(java -version 2>&1 | head -1 | awk -F'"' '{print $2}'), node $(node -v 2>/dev/null) |"
  echo
  echo "| Suite | Result | Detail |"
  echo "|---|---|---|"
  printf '%s' "$results"
  if [ -f "$run_dir/stack-status.txt" ]; then
    echo; echo "## Stack status"; echo; echo '```'; cat "$run_dir/stack-status.txt"; echo '```'
  fi
} >"$run_dir/summary.md"

echo
cat "$run_dir/summary.md"
echo
ok "Evidence saved to $run_dir"
exit "$overall"
