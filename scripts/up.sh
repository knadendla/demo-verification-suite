#!/usr/bin/env bash
# Build and start the local stack from the current checkout.
#   up.sh           build and start, wait until healthy
#   up.sh --reset   also wipe database/broker volumes first (fixes stale
#                   password errors after DB_PASSWORD in src/app/.env changes)
set -euo pipefail
source "$(dirname "$0")/lib.sh"

if [ "${1:-}" = "--reset" ]; then
  info "Removing stack and its volumes"
  compose down -v --remove-orphans
fi

info "Building and starting stack from $(git branch --show-current) @ $(git rev-parse --short HEAD)"
compose up --build --detach --wait --wait-timeout 300
compose ps --format 'table {{.Service}}\t{{.Status}}'
ok "UI: http://localhost:8888"
