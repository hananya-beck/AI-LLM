# Exercise 2: Run an open model locally (Hugging Face)

Theme: **a parent-guidance advisor**. Model: `Qwen/Qwen2.5-0.5B-Instruct`, running on my laptop's CPU with Hugging Face `transformers`. No API key, no gateway, no bill per call.

## The script

[local_llm.py](../../local_llm.py) works like `hello_llm.py`: you choose steps on the command line, and `-q` replaces the built-in question.

```bash
python local_llm.py              # all steps
python local_llm.py 2            # one reply
python local_llm.py 2t -q "..."  # temperature experiment with your own prompt
python local_llm.py --help
```

The core:

```python
from transformers import pipeline

generator = pipeline("text-generation", model="Qwen/Qwen2.5-0.5B-Instruct")

messages = [
    {"role": "system", "content": SYSTEM_PROMPT},
    {"role": "user", "content": question},
]
output = generator(messages, max_new_tokens=150)
print(output[0]["generated_text"][-1]["content"])
```

- **`pipeline("text-generation", model=...)`** downloads the model the first time (about 1 GB, into the Hugging Face cache in the user's home folder, not into the repo) and loads it into memory.
- **The messages use the same `role` / `content` shape as the Claude calls.** The pipeline applies the model's own chat template to turn them into the exact text format Qwen was trained on.
- **`max_new_tokens`** limits the length, like `max_tokens` in the API.
- **The output** contains the whole conversation with the new reply appended, so `[-1]["content"]` takes only the model's reply.

On Windows, `huggingface_hub` printed a warning about symlinks. It is harmless: without Developer Mode the cache stores copies instead of links, which only uses a bit more disk.

## Step 2: one reply

Question: *"My 4-year-old throws a tantrum every evening at bedtime. What should I do?"*

Loading the model took 19 seconds, and the reply took 14.5 seconds:

> It's important to address your child's nighttime tantrums promptly and effectively. Start by establishing a consistent bedtime routine that includes quiet activities, which can help calm them down before bed. Encourage positive behaviors like taking short breaks during the day to reduce energy levels before bed. If the behavior persists, consider seeking professional guidance from a pediatrician who specializes in children's sleep disorders.

It is fluent and on topic, but weaker than Claude's: generic advice, one odd tip ("taking short breaks during the day to reduce energy levels"), and a quick jump to a sleep specialist for a very common problem. Haiku 5.5 answered the same question in about 1.3 seconds with a more specific, practical tip.

## Step 2t: temperature

`do_sample=True`, three runs at `temperature=0.2` and three at `temperature=1.5`, `max_new_tokens=40`.

### Prompt 1: "Suggest a name for a parenting workshop about calm bedtimes. Reply with the name only."

| Temperature | Run 1 | Run 2 | Run 3 |
|---|---|---|---|
| 0.2 | "Sleeping Saver: A Parent's Guide to Calm Bedtimes" | Calm Sleep Workshop | "Sleeping Saver: A Parent's Guide to Calm Bedtimes" |
| 1.5 | Calm Nighttime Calming Program | Sleeping Mastery Workshop | Bedtime Calm Workshop |

### Prompt 2: "Describe a perfect family Saturday in one sentence."

At **0.2**, all three runs were the same sentence, word for word, until the last few words:

> A perfect family Saturday would be filled with laughter, love, and activities that bring everyone together, celebrating each other's strengths and sharing *stories of the day / stories and memories / joyous moments*.

At **1.5**, the three runs were all different:

> 1. A perfect Saturday would be spent with loved ones enjoying meals, watching TV shows, engaging in active play, and savoring homemade snacks prepared together, all the while bonding and creating cherished memories that enrich
> 2. A perfect family Saturday might feature relaxed evenings, laughter, and family games, culminating with the sharing of favorite memories.
> 3. A perfect family Saturday is filled with laughter, games, and spontaneous treats that fill your heart while the kids get cozy on a warm family day!

### What changed between the two temperatures

- **0.2: near-repetition.** The model almost always picked its most likely next token, so the runs were close copies. The same name came back twice out of three, and the sentence only changed at the very end, at the first point where two endings were almost equally likely.
- **1.5: variety, with some cost.** Less likely tokens got a real chance, so every run went a different way. The cost showed up as clumsy or odd wording ("Calm Nighttime Calming Program", "relaxed evenings" on a Saturday, a sentence that ran into the `max_new_tokens` limit and stopped mid-thought). I didn't get complete nonsense in these runs, but the quality was clearly less steady.
- **Temperature controls how adventurous the next-token choice is, not how smart the model is.** Low is good when you want consistent, repeatable answers (like a parent-guidance tip). High is good for brainstorming names, where variety matters more than polish.

Current Claude models don't allow a temperature below 1, so this experiment was only possible on a model I run myself.
