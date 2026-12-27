# Exercise 1b.4: Work out the cost

Theme: **a parent-guidance advisor**. Models: `claude-haiku-5-5` and `claude-sonnet-5-6` through Aperture.

Goal: take the `usage` of one call, calculate its price, and the price of 1,000 calls like it, for each model.

## Prices

From the assignment (list prices, December 2026, USD per 1M tokens):

| Model | Input | Output |
|---|---|---|
| `claude-haiku-5-5` | $0.10 | $0.50 |
| `claude-sonnet-5-6` | $2.00 | $10.00 |

Thinking tokens are billed as output.

## The formula

```
cost = (input_tokens × input_price + output_tokens × output_price) / 1,000,000
```

In code ([hello_llm.py](../../hello_llm.py), step `1b4`):

```python
PRICES = {
    HAIKU: {"input": 0.10, "output": 0.50},
    SONNET: {"input": 2.00, "output": 10.00},
}


def call_cost(model, usage):
    price = PRICES[model]
    return (usage.input_tokens * price["input"] + usage.output_tokens * price["output"]) / 1_000_000
```

Run it with `python hello_llm.py 1b4`, or with your own question: `python hello_llm.py 1b4 -q "..."`.

## Results

### The hard question from 1b.2 (evening schedule for three kids)

| Model | Input | Output | 1 call | 1,000 calls | Wait |
|---|---|---|---|---|---|
| `claude-haiku-5-5` | 210 | 4,124 | $0.00208 | **$2.08** | 20.5 s |
| `claude-sonnet-5-6` | 210 | 1,040 | $0.01082 | **$10.82** | 7.9 s |

Checking Haiku by hand: 210 × $0.10 = $0.000021 for input, and 4,124 × $0.50 = $0.002062 for output, so one call costs $0.002083, and 1,000 calls cost about $2.08.

Checking Sonnet by hand: 210 × $2.00 = $0.00042 for input, and 1,040 × $10.00 = $0.0104 for output, so one call costs $0.01082, and 1,000 calls cost about $10.82.

Sonnet cost **5.2 times** more.

### The simpler question from 1b.1 (bedtime tantrums, no system prompt)

| Model | Input | Output | 1 call | 1,000 calls | Wait |
|---|---|---|---|---|---|
| `claude-haiku-5-5` | 36 | 1,315 | $0.00066 | **$0.66** | 8.6 s |
| `claude-sonnet-5-6` | 36 | 677 | $0.00684 | **$6.84** | 5.4 s |

Sonnet cost **10.3 times** more.

## What I learned

- **Output is almost the whole bill.** For Haiku on the hard question, input was $0.000021 out of $0.002083, about 1%. Output is 5 times more expensive per token, and the model writes far more than it reads in short prompts like these. To cut costs, cut output: a system prompt that asks for a short answer (as in 1b.1) saves more than shortening the question.
- **The price table says Sonnet is 20 times more expensive. In practice it was 5 to 10 times.** Haiku used 2 to 4 times more output tokens, mostly thinking, so part of its lower price per token is spent on more tokens. The harder the question, the more Haiku thinks and the smaller the gap.
- **The same question doesn't cost the same every time.** Haiku's output on the hard question was 3,433 tokens in 1b.2 and 4,124 here, about 20% more. To estimate a budget, run a question several times and average, instead of trusting one call.
- **At this scale both are cheap.** 1,000 hard questions cost about $2 on Haiku and $11 on Sonnet. For a parent-guidance service, the choice depends on quality and speed more than on price: Sonnet gave the better and faster answer to the planning question, and for short tips Haiku is enough. Prices start to matter at large scale, or when a whole document is sent with every question (as in Exercise 1c).
