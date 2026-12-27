import argparse
import time

from transformers import pipeline

MODEL = "Qwen/Qwen2.5-0.5B-Instruct"

SYSTEM_PROMPT = "You are an experienced parent-guidance counselor. Answer warmly in two or three sentences."

ADVICE_QUESTION = "My 4-year-old throws a tantrum every evening at bedtime. What should I do?"

CREATIVE_QUESTION = "Suggest a name for a parenting workshop about calm bedtimes. Reply with the name only."


def load_generator():
    start = time.perf_counter()
    generator = pipeline("text-generation", model=MODEL)
    print(f"(model loaded in {time.perf_counter() - start:.1f}s)\n")
    return generator


def generate(generator, question, max_new_tokens=150, **sampling):
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": question},
    ]
    start = time.perf_counter()
    output = generator(messages, max_new_tokens=max_new_tokens, **sampling)
    elapsed = time.perf_counter() - start
    return output[0]["generated_text"][-1]["content"], elapsed


def reply(generator, question):
    text, elapsed = generate(generator, question)
    print(f"--- reply ({elapsed:.1f}s) ---")
    print(text)
    print()


def compare_temperatures(generator, question, runs=3):
    for temperature in [0.2, 1.5]:
        print(f"--- temperature={temperature} ---")
        for run in range(1, runs + 1):
            text, elapsed = generate(generator, question, max_new_tokens=40, do_sample=True, temperature=temperature)
            print(f"{run}. ({elapsed:.1f}s) {text}")
        print()


STEPS = {
    "2": ("Exercise 2: one reply from the local model", ADVICE_QUESTION, reply),
    "2t": ("Exercise 2: temperature 0.2 vs 1.5, three runs each", CREATIVE_QUESTION, compare_temperatures),
}


def shorten(text, width=70):
    return text if len(text) <= width else text[: width - 3] + "..."


def parse_args():
    steps_help = "\n".join(
        f"  {name:<4} {description}\n       default question: {shorten(question)}"
        for name, (description, question, _) in STEPS.items()
    )
    parser = argparse.ArgumentParser(
        description=f"Lecture 1, Exercise 2: run {MODEL} locally with Hugging Face transformers.",
        epilog=(
            f"steps:\n{steps_help}\n\n"
            "With no step given, all steps run in order.\n"
            "Use -q to ask your own question instead of each step's built-in question.\n"
            "The first run downloads the model (about 1 GB); after that it runs offline.\n\n"
            "examples:\n"
            "  python local_llm.py 2\n"
            '  python local_llm.py 2t -q "Suggest a name for a family board-game night."'
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("steps", nargs="*", choices=list(STEPS), metavar="STEP", help="steps to run (see below)")
    parser.add_argument("-q", "--question", help="your own question, used instead of each step's built-in question")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    generator = load_generator()
    for step in args.steps or list(STEPS):
        description, default_question, run = STEPS[step]
        question = args.question or default_question
        print(f"===== Step {step}: {description} =====")
        print(f"Question: {question}\n")
        run(generator, question)
