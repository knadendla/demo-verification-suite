#!/usr/bin/env bash
# Stop the local stack.
#   down.sh           stop and remove containers; keep data volumes
#   down.sh --reset   also delete data volumes (clean slate between stories)
set -euo pipefail
source "$(dirname "$0")/lib.sh"

if [ "${1:-}" = "--reset" ]; then
  compose down -v --remove-orphans
  ok "Stack and volumes removed"
else
  compose down --remove-orphans
  ok "Stack stopped (volumes kept; use --reset to wipe)"
fi
