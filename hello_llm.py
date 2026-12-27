import os

from openai import OpenAI

MODEL = "claude-haiku-4-5"

SYSTEM_PROMPT = (
    "You are an experienced parent-guidance counselor. "
    "You speak warmly and without judgment, and you give one practical tip. "
    "Answer in one sentence."
)

client = OpenAI(
    base_url="https://api.anthropic.com/v1/",
    api_key=os.environ["ANTHROPIC_API_KEY"],
)


def ask(messages, model=MODEL, max_tokens=200):
    response = client.chat.completions.create(
        model=model,
        max_tokens=max_tokens,
        messages=messages,
    )
    return response.choices[0].message.content, response.usage


def with_system(system, question):
    return [
        {"role": "system", "content": system},
        {"role": "user", "content": question},
    ]


def without_system(question):
    return [{"role": "user", "content": question}]


def compare_system_prompt(question):
    for label, messages in [
        ("Without system prompt", without_system(question)),
        ("With system prompt", with_system(SYSTEM_PROMPT, question)),
    ]:
        text, usage = ask(messages)
        print(f"--- {label} ---")
        print(text)
        print(usage)
        print()


if __name__ == "__main__":
    compare_system_prompt("My 4-year-old throws a tantrum every evening at bedtime. What should I do?")
