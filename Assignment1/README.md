# Assignment 1 — Scientific Conflict Detection: Inference Pipeline

`run_inference.py` sends two prompt variants for each paper pair to an LLM through any
OpenAI-compatible API. It parses the model's JSON answers and writes them to
`pair_XX/predictions.json`.

## Project layout

```text
Assignment1/
├── run_inference.py      # inference pipeline
├── requirements.txt      # Python dependencies
├── .env                  # your API configuration (not committed; see below)
├── pair_01/
│   ├── pair_01_gl.json   # gold label
│   ├── prompt1_1.md      # prompt variant 1
│   ├── prompt1_2.md      # prompt variant 2
│   └── predictions.json  # ← created by the script
├── pair_02/ ...
└── pair_03/ ...
```

## Requirements

- Python 3.9 or newer
- An API key for an OpenAI-compatible endpoint (e.g. GWDG Academic Cloud, OpenAI, Google AI
  Studio, Groq, OpenRouter, or a local vLLM/Ollama server)

## 1. Configure the API

Create a file named `.env` in the `Assignment1/` folder. The script loads it automatically.

```dotenv
API_KEY=your-api-key
BASE_URL=https://chat-ai.academiccloud.de/v1
MODEL=gemma-4-31b-it
```

You can also export the same variables in your shell instead of using a `.env` file:

```bash
export API_KEY="your-api-key"
export BASE_URL="https://chat-ai.academiccloud.de/v1"
export MODEL="gemma-4-31b-it"
```

| Variable   | Required | Also accepted                                                 |
|------------|----------|---------------------------------------------------------------|
| `API_KEY`  | yes      | `OPENAI_API_KEY`, `GEMMA_API_KEY`, `ACADEMIC_CLOUD_API_KEY`  |
| `MODEL`    | yes      | —                                                             |
| `BASE_URL` | no*      | `OPENAI_BASE_URL`                                             |

\* Leave `BASE_URL` unset only when you use the official OpenAI API.

Variables already set in your shell take precedence over values in `.env`.

> **Never commit `.env`.** It contains your API key.

### Model and hyperparameters

| Setting       | Value              | Where it's set                         |
|---------------|--------------------|----------------------------------------|
| Model         | `gemma-4-31b-it`   | `MODEL` in `.env`                      |
| Temperature   | `0.0`              | `TEMPERATURE` in `run_inference.py`    |
| Other sampling parameters | provider defaults | not set by the script        |

Temperature is fixed at `0.0` (greedy decoding), so the model gives the same answer for the
same prompt and runs can be reproduced. To try another value, edit the `TEMPERATURE` constant
near the top of `run_inference.py`. Each `predictions.json` records the temperature it was
produced with.

## 2. Install and run

Run every command below from inside the `Assignment1/` folder. Pick **one** of the two options.

### Option A — uv

```bash
uv venv                              # create .venv/
uv pip install -r requirements.txt   # install dependencies
uv run run_inference.py              # run the pipeline
```

### Option B — pip + venv

```bash
python3 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run_inference.py
```

Both options create the same `.venv/` folder from the same `requirements.txt`. You can install
with one tool and run with the other. For example, after `uv pip install`, running
`source .venv/bin/activate && python run_inference.py` works too.

## 3. Command-line options

```bash
python run_inference.py                          # all pair_* folders
python run_inference.py --pairs pair_02 pair_03  # only selected pairs
python run_inference.py --root /path/to/data     # pair folders live elsewhere
python run_inference.py -v                       # verbose (shows HTTP requests)
```

If you use uv, replace `python` with `uv run`. For example: `uv run run_inference.py --pairs pair_01`.

The script exits with code `0` when every prediction succeeds, and with `1` when any pair failed.

## 4. Output

Each pair folder gets a `predictions.json` file:

```json
{
  "pair_id": "pair_01",
  "model": "gemma-4-31b-it",
  "evaluated_at": "2026-12-06T16:20:00+00:00",
  "temperature": 0.0,
  "prompt_files": { "prompt_1": "prompt1_1.md", "prompt_2": "prompt1_2.md" },
  "prompt_1": {
    "conflicting_claim": "...",
    "conflict_type": "contradictory_results",
    "explanation": "..."
  },
  "prompt_2": { "...": "..." },
  "raw_responses": { "prompt_1": "...", "prompt_2": "..." }
}
```

- If the model's answer is not valid JSON, the prompt's entry becomes
  `{"error": "JSONDecodeError", "raw_output": "..."}`. The run does not stop.
- If the JSON is missing a field or uses an unknown `conflict_type`, the answer is kept and a
  `"warning"` field is added.
- Each run overwrites the previous `predictions.json`.

## How it works

1. **Discovery:** finds `pair_*` folders in numeric order. In each one it locates
   `prompt*_1.md`, `prompt*_2.md` and `*_gl.json`.
2. **Inference:** sends each prompt as a single user message with `temperature=0.0`, so
   results are reproducible.
3. **Parsing:** strips Markdown code fences and `<think>` blocks, extracts the outermost
   `{...}` object, and validates it against the expected schema.
4. **Retries:** retries rate limits (429), server errors (5xx) and timeouts up to 3 times. Other
   errors, such as a wrong model name or a bad API key, fail at once.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `ModuleNotFoundError: No module named 'openai'` | Dependencies aren't installed in the environment you're using. Run step 2 again. With pip, check that `.venv` is activated. |
| `ERROR: missing required configuration: api_key, model` | `.env` is missing or not in the `Assignment1/` folder, or the variable names are wrong. |
| `HTTP 404: Unknown model/service` | The `MODEL` value doesn't match the endpoint's model IDs. List the valid IDs with the snippet below. |
| `HTTP 401` / `403` | The API key is wrong or expired. |

List the models your endpoint offers:

```bash
python -c "import run_inference as r, pathlib, openai; c=r.load_config(pathlib.Path('.')); \
print('\n'.join(sorted(m.id for m in openai.OpenAI(api_key=c['api_key'], base_url=c['base_url']).models.list().data)))"
```

With uv, replace `python` with `uv run python`.
