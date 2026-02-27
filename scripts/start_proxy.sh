#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

if [ -f "$PROJECT_ROOT/.env" ]; then
    set -a
    source "$PROJECT_ROOT/.env"
    set +a
fi

PORT="${1:-4000}"

echo "Starting LiteLLM Proxy on port $PORT ..."
echo "Config: $PROJECT_ROOT/configs/litellm_config.yaml"
echo "Test:   curl http://localhost:$PORT/health"
echo ""

litellm \
    --config "$PROJECT_ROOT/configs/litellm_config.yaml" \
    --port "$PORT"
