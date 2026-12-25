#!/usr/bin/env bash
# Check that this machine can build, test and run the demo.
set -uo pipefail
source "$(dirname "$0")/lib.sh"

fail=0
check() { # name, command, expected-substring
  local out
  out="$(eval "$2" 2>&1 | head -1)"
  if [ -n "$out" ] && { [ -z "${3:-}" ] || echo "$out" | grep -q "$3"; }; then
    ok "$1: $out"
  else
    warn "$1: ${out:-not found} (expected ${3:-installed})"; fail=1
  fi
}

info "Toolchain (pinned in .mise.toml)"
check "go"     "go version"       "go1.25"
check "java"   "java -version"    "\"21"
check "maven"  "mvn -v"           "3.9"
check "node"   "node -v"          "v22"
check "yarn"   "yarn -v"          "4."

info "Docker"
check "docker" "docker info --format '{{.ServerVersion}}'"
check "compose" "docker compose version --short"

info "Git"
check "branch"   "git branch --show-current"
check "baseline" "baseline_sha"
check "origin"   "origin_repo"

info "GitHub CLI (only needed for create-issues.sh)"
if command -v gh >/dev/null 2>&1 && gh auth status >/dev/null 2>&1; then ok "gh: authenticated"
else warn "gh: not installed or not logged in (run: gh auth login)"; fi

if [ "$fail" -ne 0 ]; then
  warn "Fix the items above. If tools are missing: mise trust && mise install"
  exit 1
fi
ok "Ready"
