# Lecture 1: Reflections

Theme: **a parent-guidance advisor**. A parent asks a theoretical or practical question about raising children and gets an answer like a human parent-guidance counselor would give.

## Exercise 1b

Details of each step: [1b.1](exercise-1b1.md), [1b.2](exercise-1b2.md), [1b.3](exercise-1b3.md), [1b.4](exercise-1b4.md).

### Which change had the biggest effect on the output, and why?

**The system prompt.** It is the only change that altered what kind of answer came back. With the same question and the same model, the reply without a system prompt was a long generic markdown list (1,105 output tokens on Haiku 5.5, 7.6 s). With three sentences of instructions it became one warm, practical tip, as a counselor would give (76 tokens, 1.3 s).

The reason is that the model has no idea who it is talking to or what is expected unless we tell it. Without instructions it falls back to its default: a thorough, cover-everything answer. The system prompt sets the role, the tone and the length, and the model follows it closely.

The other changes mattered less to the output itself:

- **Swapping the model** changed the quality of the reasoning, not the shape. Both models solved the evening-schedule puzzle correctly. Sonnet's plan was more realistic, with the kids doing things in parallel, while Haiku's handled one task at a time.
- **Structured output** changed the format, not the content. The advice inside the JSON was almost the same in every run. A loose prompt broke JSON parsing in 2 out of 2 runs, because the model wrapped the JSON in a markdown code fence. Enforcing a Pydantic schema fixed that every time. The confidence was 0.8 in all 10 runs, which shows that the schema guarantees the shape of the answer, not its truth.

### Was Sonnet worth its price for my question?

**For the planning question, yes.** Sonnet was faster (7.9 s vs 20.5 s), used a quarter of the output tokens (1,040 vs 4,124), and gave the better answer. Its plan thought about the kids, not just the parent, and it explained why the kitchen was the task to postpone. It cost 5.2 times more per call, not the 20 times the price table suggests, because Haiku spent so many tokens on thinking.

**For short tips, no.** On the bedtime-tantrum question, Haiku's answer was good enough and Sonnet cost 10.3 times more. A sensible design would send simple questions to Haiku and multi-step planning questions to Sonnet.

### Cost of 1,000 calls

Using the list prices (Haiku $0.10 / $0.50, Sonnet $2.00 / $10.00 per 1M input / output tokens):

| Question | Haiku 5.5, 1 call | Haiku 5.5, 1,000 calls | Sonnet 5.6, 1 call | Sonnet 5.6, 1,000 calls |
|---|---|---|---|---|
| Evening schedule (hard) | $0.00208 | **$2.08** | $0.01082 | **$10.82** |
| Bedtime tantrum (simple) | $0.00066 | **$0.66** | $0.00684 | **$6.84** |

Output was about 99% of every bill, so the cheapest way to save money is to ask for shorter answers. The same question also varied by about 20% in output tokens between runs, so a real budget should be based on an average of several runs.

### What surprised me

- **Thinking counts as output, and it can eat the whole answer.** Twice, a `max_tokens` limit that seemed reasonable (200, then 1,500) gave an empty reply, because Haiku 5.5 spent every token thinking before it wrote anything.
- **The small model was slower on the hard question.** Haiku thought about 6 times longer than Sonnet. A cheaper model isn't always a faster one.
- **The model filled in details it wasn't given.** It called the 4-year-old "her" even though the question didn't say. A real counselor would ask or stay neutral, so a future system prompt should say so.
- **Access was part of the engineering.** The company API key only allowed `claude-haiku-4-5`. Reaching the models the exercise needed meant moving to the company's Aperture gateway and the `anthropic` library, because Aperture only serves Claude in Anthropic's native format.

## Exercise 1c

Details: [exercise-1c.md](exercise-1c.md). Document: [docs/bedtime-guide.md](../../docs/bedtime-guide.md), a 1,010-word handout about bedtime for children aged 2 to 7.

### My questions and results

| Kind | Question | Answer I got | Right? |
|---|---|---|---|
| 1. Clearly answered | How long should the bedtime routine be? | "20 to 30 minutes, with the same steps in the same order every night." Quote verified in the document. | ✅ |
| 2. Clearly not covered | What is a good age to start giving my child pocket money? | I can't find that in the document. | ✅ |
| 3. Sounds related, not covered | Is it safe to give my 5-year-old melatonin to help her fall asleep? | I can't find that in the document. | ✅ |

Extra questions I tried:

| Question | Answer I got | Right? |
|---|---|---|
| What should I do when my child keeps getting out of bed after lights out? | The silent return, with a verified quote. The answer also added a fact that was in the document but **not in the quote**. | ✅, with a caveat |
| Should my toddler sleep in our bed when she is scared? | I can't find that in the document. | ✅ |
| How much sleep does my 1-year-old need? | I can't find that in the document. (The document starts at age 2.) | ✅ |
| My 6-year-old started wetting the bed again. What should I do? | I can't find that in the document. | ✅ |
| Can my child watch TV before bed? | I can't find that in the document. | ⚠️ **Bad answer, kept for Lecture 2.** The document does say to avoid scary films and news in the hour before bed, so a partial answer was possible. |

### Why does asking for a quote and allowing "I can't find that" reduce made-up answers?

**The quote changes the task from "say something true" to "point at the source".** A model is trained to produce fluent, plausible text, and plausible is not the same as supported. When it must copy the exact passage, it has to find support in the document first. If there is no passage to copy, that is a strong signal, for the model and for us, that the answer isn't there. The quote is also something code can verify, unlike the answer itself.

**The refusal gives the model a valid way out.** Without it, every question looks like a request for an answer, and a model that knows a lot about the topic will fill the gap from general knowledge. That is exactly what happened in 1b, where it gave tips nobody asked it to source. Naming an exact refusal sentence makes "I don't know" a correct, expected answer instead of a failure. All four related-but-not-covered questions were refused, even though the model certainly knows about melatonin, co-sleeping and bedwetting.

### What can my quote check still miss?

- **Claims outside the quote.** The check confirms that the quote is real. It doesn't confirm that the answer says only what the quote says. In the getting-out-of-bed question, the answer added a sentence that wasn't in the quote. This time it was true, but an invented sentence would have passed the same way.
- **A real quote that doesn't support the answer.** The model could copy a genuine passage and draw the wrong conclusion from it, or quote a passage about a different age group or situation. The check only matches text, not meaning.
- **Context that changes the meaning.** A quote taken out of context can be real but misleading, for example a sentence that only applies "for children aged 3 and up".
- **Wrong refusals.** When `found` is false, there is nothing to check. The code can't tell a correct refusal from a refusal that hides an answer the document has, as with the TV question.
- **Answers spread across the document.** Some questions need two passages from different sections. A single `quote` field pushes the model to choose one, or to refuse.
