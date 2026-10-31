#!/usr/bin/env bash
# Validate the marketplace and every plugin. `claude plugin validate` on the
# marketplace does not open skill/agent/hook files, so each plugin is checked too.
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
strict="${1:-}"

claude plugin validate "$root" $strict

for plugin in "$root"/plugins/*/; do
  claude plugin validate "${plugin%/}" $strict
done
