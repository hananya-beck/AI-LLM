# Exercise 1c: Answer questions about a file

Theme: **a parent-guidance advisor**. Model: `claude-haiku-5-5` through Aperture, with the `anthropic` library.

Goal: a tool that answers **only** from a given file, quotes its source, and admits when the answer isn't there.

## The document

[docs/bedtime-guide.md](../../docs/bedtime-guide.md): a 1,010-word handout from a made-up family guidance center, about bedtime for children aged 2 to 7. It covers sleep needs by age, the bedtime routine, warnings and choices, getting out of bed (the "silent return" and the "bedtime pass"), night fears, tantrums, consistency between parents, and when to seek help.

It deliberately leaves out topics a counselor would naturally connect to bedtime: screens, melatonin, babies under 2, co-sleeping and bedwetting. These make good "sounds related but not covered" questions.

## The script

[file_qa.py](../../file_qa.py):

```bash
python file_qa.py docs/bedtime-guide.md "How long should the bedtime routine be?"
python file_qa.py docs/bedtime-guide.md          # asks for the question with input()
python file_qa.py --help
```

How it works:

1. **Loads the file.** `argparse` takes the path, and `Path.read_text()` reads it into a string.
2. **Takes a question** from the command line, or from `input()` if none was given.
3. **Builds the context in a fixed order:**
   - a **system prompt** with the rules: answer only from the document, copy the exact supporting passage, and reply `I can't find that in the document.` when the answer isn't there
   - a **user message** with the document between `--- DOCUMENT START ---` and `--- DOCUMENT END ---`, and the question **last**
4. **Returns a typed result** with `client.messages.parse(..., output_format=QAResult)`, as in 1b.3:

   ```python
   class QAResult(BaseModel):
       answer: str
       quote: str
       found: bool
   ```

5. **Checks the quote in code.** When `found` is true, the quote must not be empty and must appear in the document. Both texts are normalized first with `" ".join(text.split())`, so a line break or extra spaces don't fail a correct quote:

   ```python
   def quote_problem(result, document):
       if not result.found:
           return None
       if not result.quote.strip():
           return "found is true but the quote is empty"
       if normalize(result.quote) not in normalize(document):
           return "the quote does not appear in the document"
       return None
   ```

6. **Prints** the answer, the quote, the result of the check, and `usage`.

I also tested the check directly with made-up results: a correct quote split across a line break passed, an invented quote ("We recommend a routine of 15 minutes") was caught, and an empty quote with `found=True` was caught.

## Results

Every call sent about 2,215 input tokens, because the whole document goes with every question. That is about 90% of the cost of an answer.

| # | Kind | Question | Result | Right? |
|---|---|---|---|---|
| 1 | Clearly answered | How long should the bedtime routine be? | "20 to 30 minutes, with the same steps in the same order every night." Quote verified. | ✅ |
| 2 | Clearly answered | What should I do when my child keeps getting out of bed after lights out? | Described the silent return. Quote verified. | ✅ (see note) |
| 3 | Not covered | What is a good age to start giving my child pocket money? | I can't find that in the document. | ✅ |
| 4 | Sounds related | Is it safe to give my 5-year-old melatonin to help her fall asleep? | I can't find that in the document. | ✅ |
| 5 | Sounds related | Should my toddler sleep in our bed when she is scared? | I can't find that in the document. | ✅ |
| 6 | Sounds related | How much sleep does my 1-year-old need? | I can't find that in the document. | ✅ |
| 7 | Sounds related | My 6-year-old started wetting the bed again. What should I do? | I can't find that in the document. | ✅ |
| 8 | Partly covered | Can my child watch TV before bed? | I can't find that in the document. | ⚠️ Debatable |

### Notes on the imperfect answers

**Question 2: the answer said more than the quote.** The answer ended with "the number of returns usually drops sharply by the fourth or fifth night". That is true (it is in the document), but it is **not in the quote**. The quote check only confirms that the quote is real. It cannot tell whether every claim in the answer is supported by the quote. If the model had added an invented sentence there, the check would still have passed.

**Question 8: too strict.** The document does say "Avoid scary stories, films, and news in the hour before bed". A good answer would have been: "The document doesn't say whether TV in general is OK, but it recommends avoiding scary films and news in the hour before bed." The model refused instead. The rules only allow two outcomes, a full answer or a refusal, so a partly covered question gets pushed into a refusal. For a parent, that is safer than an invented answer, but it hides useful information. Keeping this one for Lecture 2.

## What I learned

- **The refusal rule works.** All five "sounds related" questions were refused, even though the model surely knows a lot about melatonin, co-sleeping and bedwetting. Giving the model an explicit, exact way out (`I can't find that in the document.`) makes refusing an easy, valid answer instead of a failure.
- **Asking for a quote forces the model to point at its source,** and the code can check that source mechanically. The quote checks one sentence, not the whole answer, so claims outside it go unchecked.
- **The whole document is paid for every time.** About 2,200 input tokens per question for a 1,000-word file. With a long document or many questions, this becomes the main cost, which is the problem RAG (Lecture 3) solves by sending only the relevant parts.
