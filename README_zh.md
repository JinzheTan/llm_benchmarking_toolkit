# LLM Benchmarking Toolkit

**[English](README.md)**

基于 [lm-evaluation-harness](https://github.com/EleutherAI/lm-evaluation-harness) + [LiteLLM Proxy](https://docs.litellm.ai/docs/simple_proxy) 的 LLM 评估 Starter。

通过 LiteLLM Proxy 统一管理多个 LLM 提供商（OpenAI、Anthropic、Google、本地模型），用 lm-eval 标准基准进行评估。

## 架构

```
lm-eval  ──▶  LiteLLM Proxy (:4000)  ──▶  OpenAI / Anthropic / Google / Ollama ...
              (OpenAI-compatible)
```

lm-eval 通过 `local-chat-completions` 模型类型连接 LiteLLM Proxy 的 OpenAI 兼容接口，Proxy 负责将请求路由到不同的 LLM 提供商。

## 快速开始

### 1. 安装依赖

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. 配置 API Keys

```bash
cp .env.example .env
# 编辑 .env，填入你的 API Keys
```

### 3. 启动 LiteLLM Proxy

```bash
bash scripts/start_proxy.sh
# 默认端口 4000，可传参: bash scripts/start_proxy.sh 8000
```

验证 Proxy 运行:

```bash
curl http://localhost:4000/health
```

### 4. 运行评估

```bash
# 快速冒烟测试 (10 条样本)
bash scripts/run_eval.sh configs/eval_quick_test.yaml

# 指定不同模型
bash scripts/run_eval.sh configs/eval_quick_test.yaml --model claude-sonnet-4-20250514

# Leaderboard 基准
bash scripts/run_eval.sh configs/eval_leaderboard.yaml

# 代码能力
bash scripts/run_eval.sh configs/eval_coding.yaml --model gpt-4o
```

## 项目结构

```
├── configs/
│   ├── litellm_config.yaml          # LiteLLM Proxy 模型路由配置
│   ├── eval_quick_test.yaml         # 快速冒烟测试
│   ├── eval_leaderboard.yaml        # Open LLM Leaderboard 基准
│   ├── eval_coding.yaml             # 代码能力基准
│   └── eval_custom_template.yaml    # 自定义评估模板
├── scripts/
│   ├── start_proxy.sh               # 启动 Proxy
│   ├── run_eval.sh                  # Shell 评估入口
│   └── run_eval.py                  # Python 评估入口 (支持多模型对比)
├── tasks/                           # 自定义任务定义
│   └── example_task.yaml
├── results/                         # 评估结果输出
├── .env.example                     # API Key 模板
└── requirements.txt
```

## 多模型对比评估

使用 Python 脚本在同一任务集上评估多个模型:

```bash
python scripts/run_eval.py \
    --models gpt-4o claude-sonnet-4-20250514 gemini-2.0-flash \
    --tasks gsm8k truthfulqa_gen \
    --output-dir ./results
```

## 添加模型

编辑 `configs/litellm_config.yaml`，在 `model_list` 中添加新模型:

```yaml
- model_name: my-new-model
  litellm_params:
    model: provider/model-id
    api_key: os.environ/MY_API_KEY
```

然后在评估时通过 `--model my-new-model` 引用。

## 自定义任务

1. 参考 `tasks/example_task.yaml` 创建任务定义
2. 在评估配置中设置 `include_path: ./tasks/`
3. 将任务名加入 `tasks` 列表

```bash
lm-eval run --config configs/eval_custom_template.yaml --include_path ./tasks/ --tasks example_qa
```

详见 [lm-eval Task Guide](https://github.com/EleutherAI/lm-evaluation-harness/blob/main/docs/new_task_guide.md)。

## 常用 lm-eval 命令

```bash
# 列出所有可用任务
lm-eval ls tasks

# 搜索任务
lm-eval ls tasks --search mmlu

# 验证配置
lm-eval validate --tasks gsm8k,hellaswag

# 限制样本数 (调试用)
lm-eval run --config configs/eval_quick_test.yaml --limit 5
```

## 注意事项

**chat-completions vs completions**

- `local-chat-completions` 仅支持 `generate_until` 类型任务 (生成式评估，如 GSM8K、TruthfulQA gen、HumanEval)
- 需要 loglikelihood 的任务 (如 MMLU 多选、ARC、HellaSwag) 需使用 `local-completions` + 支持 `/v1/completions` 端点的模型
- 大多数 API 提供商 (Anthropic, Google) 不支持 completions 端点，因此这些模型只能运行生成式任务

**并发控制**

- `num_concurrent` 控制并行请求数，根据 API rate limit 调整
- 建议从小值开始 (5)，逐步增加
