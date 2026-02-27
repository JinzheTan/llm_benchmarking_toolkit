# LLM Benchmarking Toolkit

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![lm-eval](https://img.shields.io/badge/lm--eval-v0.4-green.svg)](https://github.com/EleutherAI/lm-evaluation-harness)
[![LiteLLM](https://img.shields.io/badge/LiteLLM-proxy-orange.svg)](https://docs.litellm.ai/)

**[中文文档 (Chinese)](README_zh.md)**

A ready-to-use starter for evaluating LLMs with [lm-evaluation-harness](https://github.com/EleutherAI/lm-evaluation-harness) and [LiteLLM Proxy](https://docs.litellm.ai/docs/simple_proxy). Evaluate any model from OpenAI, Anthropic, Google, or local providers through a single unified interface.

## Table of Contents

- [Architecture](#architecture)
- [Getting Started](#getting-started)
- [Usage](#usage)
  - [Run a Quick Test](#run-a-quick-test)
  - [Switch Models](#switch-models)
  - [Multi-Model Comparison](#multi-model-comparison)
- [Project Structure](#project-structure)
- [Configuration](#configuration)
  - [Add a Model](#add-a-model)
  - [Add a Custom Task](#add-a-custom-task)
- [Useful Commands](#useful-commands)
- [Important Notes](#important-notes)
- [Acknowledgments](#acknowledgments)

## Architecture

```
lm-eval  ──>  LiteLLM Proxy (:4000)  ──>  OpenAI / Anthropic / Google / Ollama ...
              (OpenAI-compatible)
```

lm-eval connects to the LiteLLM Proxy via the `local-chat-completions` model type. The proxy provides a unified OpenAI-compatible API and routes requests to the appropriate provider. You only need to edit YAML config files to switch between models and benchmarks.

## Getting Started

### Prerequisites

- Python 3.10+
- API keys for the providers you want to evaluate (OpenAI, Anthropic, Google, etc.)
- [Ollama](https://ollama.com/) (optional, for local models)

### Installation

1. **Clone the repository**

```bash
git clone https://github.com/your-username/llm_benchmarking_toolkit.git
cd llm_benchmarking_toolkit
```

2. **Create a virtual environment and install dependencies**

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

3. **Configure API keys**

```bash
cp .env.example .env
# Edit .env and fill in your API keys
```

4. **Start the LiteLLM Proxy**

```bash
bash scripts/start_proxy.sh
```

Verify it's running:

```bash
curl http://localhost:4000/health
```

## Usage

### Run a Quick Test

Smoke test with 10 samples to verify the pipeline works end-to-end:

```bash
bash scripts/run_eval.sh configs/eval_quick_test.yaml
```

### Switch Models

Override the model in any config with the `--model` flag:

```bash
bash scripts/run_eval.sh configs/eval_quick_test.yaml --model claude-sonnet-4-20250514
bash scripts/run_eval.sh configs/eval_coding.yaml --model gemini-2.0-flash
```

### Run Standard Benchmarks

```bash
# Open LLM Leaderboard tasks (GSM8K, TruthfulQA, ...)
bash scripts/run_eval.sh configs/eval_leaderboard.yaml

# Coding benchmarks (HumanEval)
bash scripts/run_eval.sh configs/eval_coding.yaml --model gpt-4o
```

### Multi-Model Comparison

Evaluate multiple models on the same tasks and get a side-by-side summary:

```bash
python scripts/run_eval.py \
    --models gpt-4o claude-sonnet-4-20250514 gemini-2.0-flash \
    --tasks gsm8k truthfulqa_gen \
    --output-dir ./results
```

## Project Structure

```
├── configs/
│   ├── litellm_config.yaml        # LiteLLM Proxy — model routing
│   ├── eval_quick_test.yaml       # Quick smoke test
│   ├── eval_leaderboard.yaml      # Open LLM Leaderboard benchmarks
│   ├── eval_coding.yaml           # Coding benchmarks
│   └── eval_custom_template.yaml  # Template for custom evaluations
├── scripts/
│   ├── start_proxy.sh             # Start the LiteLLM Proxy
│   ├── run_eval.sh                # Shell entry point for evaluation
│   └── run_eval.py                # Python entry point (multi-model comparison)
├── tasks/                         # Custom task definitions
│   └── example_task.yaml          # Example custom task
├── results/                       # Evaluation outputs
├── .env.example                   # API key template
├── requirements.txt               # Python dependencies
├── README.md                      # This file
└── README_zh.md                   # Chinese documentation
```

## Configuration

### Add a Model

Edit `configs/litellm_config.yaml` and add an entry under `model_list`:

```yaml
- model_name: my-new-model
  litellm_params:
    model: provider/model-id
    api_key: os.environ/MY_API_KEY
```

Then reference it in evaluations with `--model my-new-model`.

### Add a Custom Task

1. Create a task YAML in `tasks/` (see `tasks/example_task.yaml` for reference)
2. Run with `--include_path`:

```bash
lm-eval run --config configs/eval_custom_template.yaml \
    --include_path ./tasks/ \
    --tasks example_qa
```

See the [lm-eval Task Guide](https://github.com/EleutherAI/lm-evaluation-harness/blob/main/docs/new_task_guide.md) for full documentation.

## Useful Commands

```bash
# List all available tasks
lm-eval ls tasks

# Search for a specific task
lm-eval ls tasks --search mmlu

# Validate task configuration
lm-eval validate --tasks gsm8k,hellaswag

# Limit samples per task (useful for debugging)
lm-eval run --config configs/eval_quick_test.yaml --limit 5
```

## Important Notes

### Chat-Completions vs Completions

| Model Type | Supported Tasks | When to Use |
|---|---|---|
| `local-chat-completions` | `generate_until` only (GSM8K, TruthfulQA gen, HumanEval) | Most API providers |
| `local-completions` | `generate_until` + `loglikelihood` (MMLU, ARC, HellaSwag) | Models with `/v1/completions` support |

Most API providers (Anthropic, Google) only support chat endpoints. Loglikelihood-based tasks like MMLU multiple-choice require the completions API, which limits them to providers that expose that endpoint.

### Concurrency

The `num_concurrent` parameter controls parallel requests to the API. Start low (5) and increase based on your provider's rate limits.

## Acknowledgments

- [EleutherAI/lm-evaluation-harness](https://github.com/EleutherAI/lm-evaluation-harness) — the evaluation framework
- [LiteLLM](https://github.com/BerriAI/litellm) — unified LLM API proxy
