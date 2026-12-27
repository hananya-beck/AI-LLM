# Exercise 1b.3: Structured output, two ways

Theme: **a parent-guidance advisor**. Model: `claude-haiku-5-5` through Aperture, with the `anthropic` library (see [exercise-1b2.md](exercise-1b2.md) for why).

Goal: get an `answer` (string) and a `confidence` (number from 0 to 1) that code can use. For example, a parent-guidance app could show the answer when confidence is high, and suggest talking to a professional when it is low.

Question for every run: *"Is it OK to let my 6-year-old use a tablet for an hour every day?"*

## (a) Ask for it

The system prompt asks for JSON, and the code parses the reply with `json.loads`. If parsing fails, it prints the raw reply.

```python
def json_by_asking(question, system, label, runs=3):
    for run in range(1, runs + 1):
        text, usage, elapsed = ask(question, system=system, max_tokens=2000)
        try:
            data = json.loads(text)
            print("answer:", data["answer"])
            print("confidence:", data["confidence"], type(data["confidence"]).__name__)
        except (json.JSONDecodeError, KeyError) as error:
            print(f"PARSE FAILED: {error!r}")
            print("raw reply:", repr(text))
```

I tried two prompts.

**Strict prompt**: says "JSON only" and shows the exact shape:

```
Reply with JSON only, in exactly this shape:
{"answer": "<your advice in two sentences>", "confidence": <a number from 0 to 1>}
```

Result: parsed correctly in **3 out of 3** runs (and 3 out of 3 in an earlier run). About 130 output tokens and 1 to 1.5 seconds each.

**Loose prompt**: asks for JSON but doesn't say "only" and gives no example:

```
Give your answer as JSON with the fields answer and confidence (0 to 1).
```

Result: parsing **failed in 2 out of 2** runs (and 2 out of 2 in an earlier test):

```
PARSE FAILED: JSONDecodeError('Expecting value: line 1 column 1 (char 0)')
raw reply: '```json\n{\n  "answer": "Yes, one hour a day is within the range most ...
```

The JSON itself was fine, but the model wrapped it in a markdown code fence (` ```json ... ``` `), so `json.loads` failed on the first character. The answers also grew to 465 to 627 output tokens, because nothing limited their length.

## (b) Enforce it

A Pydantic model defines the shape and the types, and the API has to follow it:

```python
class Advice(BaseModel):
    answer: str
    confidence: float = Field(ge=0, le=1)


response = client.messages.parse(
    model=HAIKU,
    max_tokens=2000,
    system=STRUCTURED_SYSTEM_PROMPT,
    messages=[{"role": "user", "content": question}],
    output_format=Advice,
)
advice = response.parsed_output
```

The assignment uses `client.chat.completions.parse(..., response_format=...)` from the `openai` library and reads `.choices[0].message.parsed`. In the `anthropic` library, the same idea is `client.messages.parse(..., output_format=...)`, and the result is in `.parsed_output`.

The system prompt here doesn't mention JSON at all, only the content: *"Give your advice in two sentences, and rate your confidence from 0 to 1."* The schema takes care of the shape.

Result: **2 out of 2** runs returned an `Advice` object, with `advice.confidence` a real `float`. No parsing code, no `try`/`except`.

## What I learned

- **(a) depends on wording.** The same model, with the same question, went from 3/3 to 0/2 just by changing the prompt. Code that relies on (a) breaks when someone edits the prompt or the model version changes.
- **(b) separates shape from content.** The prompt says *what* to answer, and the schema says *how* to return it. The server constrains the output to the schema, and the SDK hands back a typed object.
- **Neither one makes the content correct.** The confidence was **0.8 in all 10 runs**, across both methods. It isn't a real measure of certainty, just another piece of text the model writes, and it tends to pick a "safe" round number. Enforcing the schema guaranteed that `confidence` is a number between 0 and 1. It did not make that number mean anything. Don't make real decisions based on a model's self-reported confidence without checking it against something else.
