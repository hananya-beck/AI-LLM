import argparse
import os
import sys
from functools import cache
from pathlib import Path

from anthropic import Anthropic
from pydantic import BaseModel

MODEL = "claude-haiku-5-5"
NOT_FOUND = "I can't find that in the document."

SYSTEM_PROMPT = f"""You answer questions about a document that the user provides.

Rules:
1. Answer ONLY from the document. Do not use outside knowledge and do not guess.
2. Copy the exact passage from the document that supports your answer into "quote", word for word.
3. If the document does not contain the answer, set "found" to false, set "quote" to an empty string,
   and set "answer" to exactly: {NOT_FOUND}"""

@cache
def get_client():
    base_url = os.environ.get("LLM_BASE_URL")
    if not base_url:
        sys.exit("Set the LLM_BASE_URL environment variable to the gateway address first.")
    # Aperture authenticates by Tailscale identity and needs no key, but the SDK refuses to start without one.
    return Anthropic(base_url=base_url, api_key=os.environ.get("LLM_API_KEY", "aperture"))


class QAResult(BaseModel):
    answer: str
    quote: str
    found: bool


def build_user_message(document, question):
    return f"--- DOCUMENT START ---\n{document}\n--- DOCUMENT END ---\n\nQuestion: {question}"


def normalize(text):
    return " ".join(text.split())


def quote_problem(result, document):
    if not result.found:
        return None
    if not result.quote.strip():
        return "found is true but the quote is empty"
    if normalize(result.quote) not in normalize(document):
        return "the quote does not appear in the document"
    return None


def ask_document(document, question, model=MODEL):
    response = get_client().messages.parse(
        model=model,
        max_tokens=4000,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": build_user_message(document, question)}],
        output_format=QAResult,
    )
    return response.parsed_output, response.usage


def parse_args():
    parser = argparse.ArgumentParser(
        description="Answer a question only from a text file, with a supporting quote.",
        epilog='example:\n  python file_qa.py docs/bedtime-guide.md "How long should the bedtime routine be?"',
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("path", type=Path, help="path to a .txt or .md file")
    parser.add_argument("question", nargs="?", help="your question (if left out, you are asked for it)")
    parser.add_argument("-m", "--model", default=MODEL, help=f"model to use (default: {MODEL})")
    return parser.parse_args()


def main():
    args = parse_args()
    document = args.path.read_text(encoding="utf-8")
    question = args.question or input("Question: ")

    result, usage = ask_document(document, question, args.model)

    print(f"Question: {question}")
    print(f"Found:    {result.found}")
    print(f"Answer:   {result.answer}")
    print(f"Quote:    {result.quote!r}")
    problem = quote_problem(result, document)
    if problem:
        print(f"WARNING:  {problem}")
    elif result.found:
        print("Check:    quote verified in the document")
    print(f"Usage:    input_tokens={usage.input_tokens} output_tokens={usage.output_tokens}")


if __name__ == "__main__":
    main()
