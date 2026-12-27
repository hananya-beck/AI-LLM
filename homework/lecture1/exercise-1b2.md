# Exercise 1b.2: Swap the model

Theme: **a parent-guidance advisor**.

Goal: ask a harder question that needs a few steps of thinking, run it on `claude-haiku-5-5` and on `claude-sonnet-5-6`, and compare the answer, the wait and `usage`.

## Why the code changed first

### What forced the change

Up to 1b.1, [hello_llm.py](../../hello_llm.py) used the `openai` library against Anthropic's OpenAI-compatible endpoint (`https://api.anthropic.com/v1/`) with my API key. On that key, every model except `claude-haiku-4-5` returned `429 rate_limit_error`. I tested all 16 models the API lists. The key belongs to the company's Claude Console organization, and its workspace only allows the cheapest model, so there was no second model to compare.

SeatGeek has an internal AI gateway, **Aperture**, at `http://ai.seatgeek.ts.net`. Through Aperture, `claude-haiku-5-5` and `claude-sonnet-5-6` both work. But Aperture serves Claude models **only in Anthropic's native format** (`/v1/messages`), not in OpenAI's chat-completions format. The `openai` library got this answer from it:

```
model "claude-haiku-5-5" is available via anthropic_messages, not openai_chat
```

So to reach the models the exercise asks for, I switched from the `openai` library to Anthropic's own `anthropic` library, pointed at Aperture. The commits for Exercise 1 and 1b.1 stay as they were, with the `openai` version.

### What changed in the code

| | `openai` library (before) | `anthropic` library (now) |
|---|---|---|
| Client | `OpenAI(base_url=..., api_key=...)` | `Anthropic(base_url=..., api_key=...)` |
| Server | `api.anthropic.com/v1/` | Aperture, `http://ai.seatgeek.ts.net` |
| API key | `ANTHROPIC_API_KEY` from the environment | Not needed. Aperture knows who I am from Tailscale. The SDK still demands some value, so the code passes a placeholder. |
| Call | `client.chat.completions.create(...)` | `client.messages.create(...)` |
| System prompt | A message with `role: "system"` inside `messages` | A separate `system=` parameter |
| Reply text | `response.choices[0].message.content` | `response.content`, a list of blocks, where the `text` blocks hold the answer |
| Usage | `prompt_tokens`, `completion_tokens` | `input_tokens`, `output_tokens`, plus `output_tokens_details.thinking_tokens` |

The server address comes from the `LLM_BASE_URL` environment variable, with Aperture as the default. I didn't use `ANTHROPIC_BASE_URL`, because Claude Code reads that variable too: setting it for the whole user account would also reroute Claude Code.

### What we gain

- **The right models.** We can run the models the exercise names, through the company gateway.
- **No secret in the environment.** Aperture authenticates by Tailscale identity, so there is no API key to leak or rotate.
- **The real API.** The native Messages API is what Anthropic documents first. It shows things the OpenAI-compatible layer hides, such as separate content blocks for thinking and text, and a count of thinking tokens.
- **The cost of switching was small.** As the assignment says, switching providers mostly means changing the client, the address and the model. The rest of the code (questions, prompts, comparison) didn't change.

## The experiment

Question (same for both models, no system prompt, `max_tokens=8000`):

> I'm home alone with three kids: ages 3, 8 and 13. Dinner ends at 18:45. The 3-year-old's bedtime routine takes 25 minutes and she must be asleep by 19:45. The 8-year-old needs 20 minutes of reading with me and must be in bed by 20:45. The 13-year-old has a math test tomorrow and wants 30 minutes of help, but she gets grumpy after 21:30. I also need 15 minutes to clean the kitchen. Build me an evening schedule that works, and tell me what to do if the 3-year-old's routine runs 15 minutes late.

### Results

| Model | Wait | Input tokens | Output tokens | Of which thinking |
|---|---|---|---|---|
| `claude-haiku-5-5` | 17.7 s | 210 | 3,433 | 2,660 |
| `claude-sonnet-5-6` | 7.6 s | 210 | 995 | 444 |

**Haiku** built a valid sequential schedule: kitchen 18:45–19:00, the 3-year-old's routine 19:00–19:25, reading 19:30–19:50, math 20:10–20:40. Every deadline is met. For the late case, it gave a priority list (toddler first, shorten reading, slide math, move the kitchen).

**Sonnet** built a schedule with one column per person, so the kids do things in parallel while I'm busy (the 13-year-old starts problems alone, the 8-year-old gets ready for bed during math help). It starts the 3-year-old's routine right after dinner and leaves the kitchen for last, because it is the only task without a deadline. For the late case, it gave a concrete shifted timetable and said that every deadline still holds.

Both answers are correct. Sonnet's is more realistic and closer to what a human counselor would suggest: it plans for the kids, not just for the parent, and it explains why the kitchen is the flexible task.

### A surprise: thinking tokens

The first run used `max_tokens=1500`. Haiku returned **an empty answer**: `stop_reason` was `max_tokens`, and all 1,500 output tokens were thinking. The model "thinks" before it answers, and thinking counts toward `max_tokens` and is billed as output. Raising the limit to 8,000 fixed it.

Haiku thought six times longer than Sonnet (2,660 vs 444 thinking tokens) and so was also **slower**. The small model needed more steps to solve the puzzle that the larger model solved quickly.

### Was Sonnet worth it?

Using the list prices from the assignment:

- Haiku: 210 × $0.10/1M + 3,433 × $0.50/1M ≈ **$0.0017**
- Sonnet: 210 × $2.00/1M + 995 × $10.00/1M ≈ **$0.0104**

Sonnet cost about 6 times more for this question, not the 20 times the price table suggests, because Haiku spent so many more output tokens on thinking. It was also faster and gave the better answer. For a planning question like this one, Sonnet was worth it. For short, simple tips (as in 1b.1), Haiku is enough.
