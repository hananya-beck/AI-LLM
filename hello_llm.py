import argparse
import json
import os
import sys
import time
from functools import cache

from anthropic import Anthropic
from pydantic import BaseModel, Field

HAIKU = "claude-haiku-5-5"
SONNET = "claude-sonnet-5-6"

# List prices from the assignment, December 2026, in USD per 1M tokens. Thinking is billed as output.
PRICES = {
    HAIKU: {"input": 0.10, "output": 0.50},
    SONNET: {"input": 2.00, "output": 10.00},
}

SYSTEM_PROMPT = (
    "You are an experienced parent-guidance counselor. "
    "You speak warmly and without judgment, and you give one practical tip. "
    "Answer in one sentence."
)

HELLO_QUESTION = "Say hello in one sentence."

TANTRUM_QUESTION = "My 4-year-old throws a tantrum every evening at bedtime. What should I do?"

HARD_QUESTION = (
    "I'm home alone with three kids: ages 3, 8 and 13. Dinner ends at 18:45. "
    "The 3-year-old's bedtime routine takes 25 minutes and she must be asleep by 19:45. "
    "The 8-year-old needs 20 minutes of reading with me and must be in bed by 20:45. "
    "The 13-year-old has a math test tomorrow and wants 30 minutes of help, but she gets "
    "grumpy after 21:30. I also need 15 minutes to clean the kitchen. "
    "Build me an evening schedule that works, and tell me what to do if the "
    "3-year-old's routine runs 15 minutes late."
)

JSON_SYSTEM_PROMPT = (
    "You are an experienced parent-guidance counselor. "
    "Reply with JSON only, in exactly this shape: "
    '{"answer": "<your advice in two sentences>", "confidence": <a number from 0 to 1>}'
)

LOOSE_JSON_SYSTEM_PROMPT = (
    "You are an experienced parent-guidance counselor. "
    "Give your answer as JSON with the fields answer and confidence (0 to 1)."
)

STRUCTURED_SYSTEM_PROMPT = (
    "You are an experienced parent-guidance counselor. "
    "Give your advice in two sentences, and rate your confidence from 0 to 1."
)

JSON_QUESTION = "Is it OK to let my 6-year-old use a tablet for an hour every day?"


class Advice(BaseModel):
    answer: str
    confidence: float = Field(ge=0, le=1)


@cache
def get_client():
    base_url = os.environ.get("LLM_BASE_URL")
    if not base_url:
        sys.exit("Set the LLM_BASE_URL environment variable to the gateway address first.")
    # Aperture authenticates by Tailscale identity and needs no key, but the SDK refuses to start without one.
    return Anthropic(base_url=base_url, api_key=os.environ.get("LLM_API_KEY", "aperture"))


def ask(question, model=HAIKU, system=None, max_tokens=200):
    extra = {"system": system} if system else {}
    start = time.perf_counter()
    response = get_client().messages.create(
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
    show("Without system prompt", *ask(question, max_tokens=2000))
    show("With system prompt", *ask(question, system=SYSTEM_PROMPT, max_tokens=2000))


def compare_models(question):
    for model in [HAIKU, SONNET]:
        show(model, *ask(question, model=model, max_tokens=8000))


def json_by_asking(question, system, label, runs=3):
    for run in range(1, runs + 1):
        text, usage, elapsed = ask(question, system=system, max_tokens=2000)
        print(f"--- (a) {label} run {run} ({elapsed:.1f}s, output_tokens={usage.output_tokens}) ---")
        try:
            data = json.loads(text)
            print("answer:", data["answer"])
            print("confidence:", data["confidence"], type(data["confidence"]).__name__)
        except (json.JSONDecodeError, KeyError) as error:
            print(f"PARSE FAILED: {error!r}")
            print("raw reply:", repr(text))
        print()


def json_by_schema(question, runs=2):
    for run in range(1, runs + 1):
        response = get_client().messages.parse(
            model=HAIKU,
            max_tokens=2000,
            system=STRUCTURED_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": question}],
            output_format=Advice,
        )
        advice = response.parsed_output
        print(f"--- (b) run {run} (output_tokens={response.usage.output_tokens}) ---")
        print("type:", type(advice).__name__)
        print("answer:", advice.answer)
        print("confidence:", advice.confidence, type(advice.confidence).__name__)
        print()


def call_cost(model, usage):
    price = PRICES[model]
    return (usage.input_tokens * price["input"] + usage.output_tokens * price["output"]) / 1_000_000


def compare_costs(question, calls=1000):
    rows = []
    for model in [HAIKU, SONNET]:
        _, usage, elapsed = ask(question, model=model, max_tokens=8000)
        cost = call_cost(model, usage)
        rows.append((model, usage.input_tokens, usage.output_tokens, cost, cost * calls, elapsed))
    print(f"{'model':<18} {'input':>6} {'output':>7} {'1 call':>10} {f'{calls:,} calls':>12} {'wait':>6}")
    for model, input_tokens, output_tokens, cost, total, elapsed in rows:
        print(f"{model:<18} {input_tokens:>6} {output_tokens:>7} {f'${cost:.5f}':>10} {f'${total:.2f}':>12} {elapsed:>5.1f}s")
    print(f"\nSonnet / Haiku cost ratio for this question: {rows[1][3] / rows[0][3]:.1f}x\n")


def say_hello(question):
    show("Exercise 1", *ask(question, max_tokens=2000))


def structured_output(question):
    json_by_asking(question, JSON_SYSTEM_PROMPT, "strict prompt")
    json_by_asking(question, LOOSE_JSON_SYSTEM_PROMPT, "loose prompt", runs=2)
    json_by_schema(question)


STEPS = {
    "1": ("Exercise 1: say hello and print usage", HELLO_QUESTION, say_hello),
    "1b1": ("Exercise 1b.1: same question with and without a system prompt", TANTRUM_QUESTION, compare_system_prompt),
    "1b2": ("Exercise 1b.2: hard question on Haiku vs Sonnet", HARD_QUESTION, compare_models),
    "1b3": ("Exercise 1b.3: structured output, by asking (a) and by schema (b)", JSON_QUESTION, structured_output),
    "1b4": ("Exercise 1b.4: price of one call and of 1,000 calls, Haiku vs Sonnet", HARD_QUESTION, compare_costs),
}


def shorten(text, width=70):
    return text if len(text) <= width else text[: width - 3] + "..."


def parse_args():
    steps_help = "\n".join(
        f"  {name:<5} {description}\n        default question: {shorten(question)}"
        for name, (description, question, _) in STEPS.items()
    )
    parser = argparse.ArgumentParser(
        description="Lecture 1 exercises: calling Claude through Aperture.",
        epilog=(
            f"steps:\n{steps_help}\n\n"
            "With no step given, all steps run in order.\n"
            "Each step has a built-in question. Use -q to ask your own question instead;\n"
            "it replaces the built-in question in every step you run.\n\n"
            "examples:\n"
            "  python hello_llm.py 1b2\n"
            '  python hello_llm.py 1b1 1b3 -q "How do I talk to my child about divorce?"'
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("steps", nargs="*", choices=list(STEPS), metavar="STEP", help="steps to run (see below)")
    parser.add_argument(
        "-q", "--question", help="your own question (prompt), used instead of each step's built-in question"
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    for step in args.steps or list(STEPS):
        description, default_question, run = STEPS[step]
        question = args.question or default_question
        print(f"===== Step {step}: {description} =====")
        print(f"Question: {question}\n")
        run(question)
