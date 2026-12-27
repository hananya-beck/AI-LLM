# Exercise 1b.1: System prompt

Theme: **a parent-guidance advisor**. A parent asks a theoretical or practical question about raising children and gets an answer like a human parent-guidance counselor would give.

This step extends [hello_llm.py](../../hello_llm.py). Model: `claude-haiku-4-5` (see [exercise-1.md](exercise-1.md) for why it isn't `claude-haiku-5-5`).

## What I changed

I added a helper `ask()` that sends a message list and returns the text and `usage`, and I sent the same question twice:

- once with only a `user` message
- once with a `system` message before it

System prompt:

```
You are an experienced parent-guidance counselor.
You speak warmly and without judgment, and you give one practical tip.
Answer in one sentence.
```

Question: *"My 4-year-old throws a tantrum every evening at bedtime. What should I do?"*

`max_tokens` was 200 in both calls.

## Result

**Without system prompt** (200 output tokens, 29 input):

> Here are practical strategies that often help:
>
> **Before bedtime:** Establish a consistent routine ... Wind down 30-60 minutes before bed ...
> **During a tantrum:** Stay calm ... Use brief, simple language ...
> **Prevention:** Give choices earlier in the routine ... Use a visual schedule so bedtime feels predictable
> \-

The reply was **cut off mid-list**: it used exactly 200 output tokens, the `max_tokens` cap.

**With system prompt** (42 output tokens, 59 input):

> Try giving her a 10-minute "warning" before bed with a simple countdown ("We're reading two stories, then bedtime!"), so the transition feels predictable rather than sudden.

## What I learned

- Without instructions, the model defaults to a long generic list in markdown. It doesn't know who it is talking to or how long the answer should be.
- The system prompt changed the role (counselor), the tone (warm) and the shape (one sentence, one tip).
- The system prompt costs input tokens (59 instead of 29), but it cut output from 200 to 42. Output is about 5 times more expensive, so the call got cheaper overall.
- `max_tokens` doesn't make the model shorter. It only cuts the reply off at the limit, so the length has to come from the prompt.
- The model wrote "her" even though the question didn't say whether the child is a boy or a girl. It filled in a detail it didn't have.
