# Exercise 1: Hello, LLM

## What I did

I wrote [hello_llm.py](../../hello_llm.py), a script that calls Claude through the `openai` library.

```python
import os

from openai import OpenAI

client = OpenAI(
    base_url="https://api.anthropic.com/v1/",
    api_key=os.environ["ANTHROPIC_API_KEY"],
)

response = client.chat.completions.create(
    model="claude-haiku-4-5",
    max_tokens=100,
    messages=[
        {"role": "user", "content": "Say hello in one sentence."},
    ],
)

print(response.choices[0].message.content)
print(response.usage)
```

### How it works

- **`base_url`** points the OpenAI library at Anthropic's server, which accepts the same request shape. Switching to another provider only means changing `base_url`, `api_key` and `model`.
- **`api_key`** is read from an environment variable, not written in the code, so it never ends up in git.
- **`model`** chooses which model answers.
- **`messages`** is the whole conversation, as a list of messages that each have a `role` (system / user / assistant) and `content`. The model keeps no memory between calls, so each call sends the full context again.
- **`max_tokens`** caps the length of the reply. A reply that stops mid-sentence is a sign the cap is too low.
- **`choices[0]`**: the API can return several alternative replies, and we take the first one.
- **`usage`** shows the tokens we paid for: `prompt_tokens` are what we sent (input), and `completion_tokens` are what the model wrote (output). Output costs more per token.

## Result of the run

```
Hello! How can I help you today?
CompletionUsage(completion_tokens=12, prompt_tokens=13, total_tokens=25, completion_tokens_details=None, prompt_tokens_details=None)
```

- The reply is one sentence, as requested.
- 13 input tokens. That is more than the sentence itself, because the structure of the conversation (roles and message format) is counted too.
- 12 output tokens, for 25 tokens in total.

## Problem: access to models

The exercise asks for `claude-haiku-5-5`, but on this account every 5.x model (and `claude-sonnet-4-6`) returned **429 `rate_limit_error`** on every try, including after waiting. The key itself is valid, because the server recognized the organization. I tried every model on the list, and only `claude-haiku-4-5` answered, so the script uses it for now.

A 429 that comes with no details about the limit usually means the account has no access or no credit for those models. Check Limits and Billing in the [Anthropic Console](https://console.anthropic.com/settings/limits).

## Note on the environment variable

`setx` saves the variable only for terminals opened **after** it runs. A terminal that was already open won't see `ANTHROPIC_API_KEY`, so open a new one.
