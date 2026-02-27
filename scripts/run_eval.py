#!/usr/bin/env python3
"""Programmatic evaluation runner using lm-eval Python API.

Supports evaluating multiple models on the same task set for comparison.

Usage:
    python scripts/run_eval.py --models gpt-4o claude-sonnet-4-20250514 --tasks gsm8k truthfulqa_gen
    python scripts/run_eval.py --models gpt-4o-mini --tasks hellaswag --limit 10
"""

import argparse
import json
import sys
from pathlib import Path

import lm_eval


def run_single_eval(
    model_name: str,
    tasks: list[str],
    base_url: str = "http://localhost:4000/v1/chat/completions",
    num_fewshot: int | None = None,
    limit: int | None = None,
    output_dir: str = "./results",
    num_concurrent: int = 10,
) -> dict:
    model_args = (
        f"model={model_name},"
        f"base_url={base_url},"
        f"num_concurrent={num_concurrent},"
        f"max_retries=3,"
        f"tokenizer_backend=None"
    )

    results = lm_eval.simple_evaluate(
        model="local-chat-completions",
        model_args=model_args,
        tasks=tasks,
        num_fewshot=num_fewshot,
        limit=limit,
        log_samples=True,
    )

    out_path = Path(output_dir) / model_name.replace("/", "_")
    out_path.mkdir(parents=True, exist_ok=True)
    results_file = out_path / "results.json"

    serializable = results.get("results", results)
    with open(results_file, "w") as f:
        json.dump(serializable, f, indent=2, default=str)

    print(f"[{model_name}] Results saved to {results_file}")
    return results


def main():
    parser = argparse.ArgumentParser(description="Run LLM evaluations via LiteLLM proxy")
    parser.add_argument("--models", nargs="+", required=True, help="Model names (as defined in LiteLLM proxy)")
    parser.add_argument("--tasks", nargs="+", required=True, help="lm-eval task names")
    parser.add_argument("--base-url", default="http://localhost:4000/v1/chat/completions")
    parser.add_argument("--num-fewshot", type=int, default=None)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--output-dir", default="./results")
    parser.add_argument("--num-concurrent", type=int, default=10)
    args = parser.parse_args()

    all_results = {}

    for model_name in args.models:
        print(f"\n{'='*60}")
        print(f"Evaluating: {model_name}")
        print(f"Tasks:      {', '.join(args.tasks)}")
        print(f"{'='*60}\n")

        try:
            result = run_single_eval(
                model_name=model_name,
                tasks=args.tasks,
                base_url=args.base_url,
                num_fewshot=args.num_fewshot,
                limit=args.limit,
                output_dir=args.output_dir,
                num_concurrent=args.num_concurrent,
            )
            all_results[model_name] = result.get("results", {})
        except Exception as e:
            print(f"[{model_name}] Evaluation failed: {e}", file=sys.stderr)
            all_results[model_name] = {"error": str(e)}

    if len(args.models) > 1:
        print(f"\n{'='*60}")
        print("Comparison Summary")
        print(f"{'='*60}")
        for model_name, results in all_results.items():
            print(f"\n--- {model_name} ---")
            if "error" in results:
                print(f"  ERROR: {results['error']}")
                continue
            for task, metrics in results.items():
                if isinstance(metrics, dict):
                    for k, v in metrics.items():
                        if k.endswith(",none") or k.startswith("acc"):
                            print(f"  {task}/{k}: {v}")


if __name__ == "__main__":
    main()
