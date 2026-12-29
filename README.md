# AI-LLM

My work for an AI engineering course. The project theme is a **parent-guidance advisor**: a parent asks a theoretical or practical question about raising children and gets an answer like a human parent-guidance counselor would give. The system grows layer by layer, one lecture at a time.

## What's here so far (Lecture 1)

| File | What it does |
|---|---|
| [hello_llm.py](hello_llm.py) | First calls to Claude: a system prompt, Haiku vs Sonnet on a hard question, structured JSON output (by asking and by schema), and the cost of 1,000 calls. Run `python hello_llm.py --help` to list the steps. |
| [file_qa.py](file_qa.py) | Answers questions **only** from a text file, copies the supporting quote, checks in code that the quote really appears in the file, and replies "I can't find that in the document." when the answer isn't there. |
| [local_llm.py](local_llm.py) | Runs a small open model (`Qwen/Qwen2.5-0.5B-Instruct`) on the CPU with Hugging Face `transformers`, and compares low and high temperature. |
| [docs/bedtime-guide.md](docs/bedtime-guide.md) | A short parent handout about bedtime for children aged 2 to 7, used as the document for `file_qa.py`. |
| [homework/lecture1/](homework/lecture1/) | One write-up per exercise (what I did, the results, what I learned) and [reflections.md](homework/lecture1/reflections.md). |

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows
# source .venv/bin/activate       # macOS / Linux
pip install -r requirements.txt
```

Examples:

```bash
python hello_llm.py 1b2
python hello_llm.py 1b3 -q "Should I let my baby cry it out?"
python file_qa.py docs/bedtime-guide.md "How long should the bedtime routine be?"
python local_llm.py 2t
```

`hello_llm.py` and `file_qa.py` read two environment variables:

| Variable | Required | What it is |
|---|---|---|
| `LLM_BASE_URL` | Yes | The address of a server that accepts Anthropic's Messages API, for example `https://api.anthropic.com` or a company gateway |
| `LLM_API_KEY` | Only if the server needs a key | Your API key, for example from the Claude Console. Left unset for Aperture, which needs no key. |

On Windows, set them with `setx` and open a new terminal:

```powershell
setx LLM_BASE_URL "https://api.anthropic.com"
setx LLM_API_KEY "sk-ant-..."
```

## Why Anthropic's library and Aperture

The course suggests calling Claude with the `openai` library, pointed at Anthropic's OpenAI-compatible endpoint, and Exercise 1 and 1b.1 were written that way. Two things changed that from Exercise 1b.2 on:

1. **Model access.** My API key belongs to my company's Claude Console organization, and its workspace only allows the cheapest model, `claude-haiku-4-5`. Every other model, including `claude-haiku-5-5` and `claude-sonnet-5-6` that the exercises need, returned `429 rate_limit_error`.
2. **The company gateway.** My company has an internal AI gateway, **Aperture**. Through Aperture the newer models work, and there is no API key to manage: Aperture identifies me by my Tailscale identity. But Aperture serves Claude only in Anthropic's native Messages format, not in OpenAI's chat-completions format, so the `openai` library can't reach Claude there.

So the scripts use Anthropic's own `anthropic` Python library, pointed at Aperture. This gives access to the models the course needs, removes the API key from the environment, and uses the native Messages API, which exposes details the compatibility layer hides, such as separate thinking blocks and thinking-token counts. The full story is in [exercise-1b2.md](homework/lecture1/exercise-1b2.md).

Without access to Aperture, set `LLM_BASE_URL` to `https://api.anthropic.com` and `LLM_API_KEY` to your own Anthropic API key. No code changes are needed.
