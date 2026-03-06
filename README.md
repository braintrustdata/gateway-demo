# gateway-demo

Small demo that runs Braintrust evals against multiple models through the Braintrust Gateway using the OpenAI Python client.

## What it does

- Loads a small demo dataset with 3 prompts
- Calls `chat.completions.create` for each model in a model matrix
- Logs eval runs to Braintrust
- Scores responses with:
  - `exact_match_scorer`
  - `non_empty_scorer`
  - `latency_scorer`

Main script: `eval_gateway_demo.py`

## Requirements

- Python 3.10+
- A valid Braintrust API key

Install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
uv pip install -r requirements.txt
```

## Configuration

Copy the example env file, then fill in your real key:

```bash
cp .env.example .env
```

Set environment variables in `.env`:

```bash
BRAINTRUST_API_KEY=...
BRAINTRUST_PROJECT=gateway-demo
BRAINTRUST_GATEWAY_BASE_URL=https://gateway.braintrust.dev/v1
GATEWAY_MODELS=claude-sonnet-4-5,claude-haiku-4-5,gpt-5.1,gpt-4o,moonshotai/Kimi-K2.5,openai/gpt-oss-120b
```

Notes:

- `BRAINTRUST_API_KEY` is required.
- `BRAINTRUST_PROJECT` defaults to `gateway-demo`.
- `BRAINTRUST_GATEWAY_BASE_URL` defaults to `https://gateway.braintrust.dev/v1`.
- `GATEWAY_MODELS` is optional. If omitted, the script uses its built-in default model list.

## Run

```bash
source .venv/bin/activate
python eval_gateway_demo.py
```

The script creates one experiment per model with names like:

- `gateway-demo-claude-sonnet-4-5`
- `gateway-demo-gpt-4o`

## Customize

- Edit `DEMO_DATA` in `eval_gateway_demo.py` to change prompts/expected outputs.
- Edit `DEFAULT_MODEL_MATRIX` to change default models.
- Adjust scorer logic in:
  - `exact_match_scorer`
  - `non_empty_scorer`
  - `latency_scorer`

## Docs

- Braintrust Gateway docs: https://www.braintrust.dev/docs/deploy/gateway
