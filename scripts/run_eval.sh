#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

usage() {
    cat <<EOF
Usage: $0 <config> [--model <model_name>] [extra lm-eval args...]

Arguments:
  <config>            Path to eval config YAML (e.g. configs/eval_quick_test.yaml)
  --model <name>      Override the model name in config (must exist in LiteLLM proxy)

Examples:
  $0 configs/eval_quick_test.yaml
  $0 configs/eval_leaderboard.yaml --model claude-sonnet-4-20250514
  $0 configs/eval_coding.yaml --model gemini-2.0-flash --limit 50
EOF
    exit 1
}

if [ $# -lt 1 ]; then
    usage
fi

CONFIG="$1"
shift

EXTRA_ARGS=()
MODEL_OVERRIDE=""

while [ $# -gt 0 ]; do
    case "$1" in
        --model)
            MODEL_OVERRIDE="$2"
            shift 2
            ;;
        *)
            EXTRA_ARGS+=("$1")
            shift
            ;;
    esac
done

CMD=(lm-eval run --config "$CONFIG")

if [ -n "$MODEL_OVERRIDE" ]; then
    CMD+=(--model_args "model=$MODEL_OVERRIDE")
fi

if [ ${#EXTRA_ARGS[@]} -gt 0 ]; then
    CMD+=("${EXTRA_ARGS[@]}")
fi

echo "Running: ${CMD[*]}"
echo ""

"${CMD[@]}"
