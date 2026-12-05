#!/bin/bash
# Call local Ollama with a prepared request JSON.
# Never pass CRM tokens to the inference process.
#
# Usage:
#   OLLAMA_HOST=<OLLAMA_HOST> ./call_ollama.sh <request.json> <out.json>
#   ./call_ollama.sh --help
#
# Default host is http://127.0.0.1:11434
set -euo pipefail

if [[ "${1:-}" == "--help" || "${1:-}" == "-h" || $# -eq 0 ]]; then
  cat <<'EOF'
Usage: call_ollama.sh <request.json> <out.json>

Posts request.json to ${OLLAMA_HOST}/api/generate (default
http://127.0.0.1:11434) and writes the response to out.json.

The curl process unsets NOTION_TOKEN, NOTION_API_KEY, HUBSPOT_TOKEN,
HUBSPOT_API_KEY, CRM_TOKEN, and CRM_API_KEY so a leaked environment
does not reach the inference machine's HTTP helper.
EOF
  exit 0
fi

REQ="${1:?request json}"
OUT="${2:?output json}"
HOST="${OLLAMA_HOST:-http://127.0.0.1:11434}"

if [[ ! -f "$REQ" ]]; then
  echo "ERROR: request file not found: $REQ" >&2
  exit 2
fi

env -u NOTION_TOKEN -u NOTION_API_KEY -u HUBSPOT_TOKEN -u HUBSPOT_API_KEY \
    -u CRM_TOKEN -u CRM_API_KEY \
  curl -sS -m 900 "${HOST}/api/generate" \
    -H 'Content-Type: application/json' \
    -d @"$REQ" \
    -o "$OUT"
