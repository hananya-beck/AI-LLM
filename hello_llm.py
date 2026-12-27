import os
import time

from anthropic import Anthropic

BASE_URL = os.environ.get("LLM_BASE_URL", "http://ai.seatgeek.ts.net")
HAIKU = "claude-haiku-5-5"
SONNET = "claude-sonnet-5-6"

SYSTEM_PROMPT = (
    "You are an experienced parent-guidance counselor. "
    "You speak warmly and without judgment, and you give one practical tip. "
    "Answer in one sentence."
)

HARD_QUESTION = (
    "I'm home alone with three kids: ages 3, 8 and 13. Dinner ends at 18:45. "
    "The 3-year-old's bedtime routine takes 25 minutes and she must be asleep by 19:45. "
    "The 8-year-old needs 20 minutes of reading with me and must be in bed by 20:45. "
    "The 13-year-old has a math test tomorrow and wants 30 minutes of help, but she gets "
    "grumpy after 21:30. I also need 15 minutes to clean the kitchen. "
    "Build me an evening schedule that works, and tell me what to do if the "
    "3-year-old's routine runs 15 minutes late."
)

# Aperture authenticates by Tailscale identity, but the SDK refuses to start without some key.
client = Anthropic(base_url=BASE_URL, api_key="aperture")


def ask(question, model=HAIKU, system=None, max_tokens=200):
    extra = {"system": system} if system else {}
    start = time.perf_counter()
    response = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        messages=[{"role": "user", "content": question}],
        **extra,
    )
    elapsed = time.perf_counter() - start
    text = "".join(block.text for block in response.content if block.type == "text")
    return text, response.usage, elapsed


def show(label, text, usage, elapsed):
    print(f"--- {label} ({elapsed:.1f}s) ---")
    print(text)
    thinking = getattr(usage.output_tokens_details, "thinking_tokens", 0) if usage.output_tokens_details else 0
    print(f"input_tokens={usage.input_tokens} output_tokens={usage.output_tokens} (of which thinking={thinking})")
    print()


def compare_system_prompt(question):
    show("Without system prompt", *ask(question))
    show("With system prompt", *ask(question, system=SYSTEM_PROMPT))


def compare_models(question):
    for model in [HAIKU, SONNET]:
        show(model, *ask(question, model=model, max_tokens=8000))


if __name__ == "__main__":
    compare_models(HARD_QUESTION)
