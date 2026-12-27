"""Grounded CLI assistant over the bettergov.ph library vault.

    python bot/main.py "How do I get a Philippine passport?"
    python bot/main.py "NBI clearance requirements" --offline
    python bot/main.py "How do I get a TIN?" --provider ollama
"""

import argparse
import sys
import textwrap
from pathlib import Path

from dotenv import load_dotenv

import assistant
from corpus import load_documents
from providers import PROVIDERS, ProviderError, prepare
from retrieval import BM25Index

RULE = "─" * 68


def parse_args(argv):
    parser = argparse.ArgumentParser(
        prog="bettergov-bot",
        description="Ask the bettergov.ph library vault a question and get a grounded answer.",
    )
    parser.add_argument("question", nargs="*", help="what you want to know")
    parser.add_argument("--provider", choices=sorted(PROVIDERS), default="openrouter")
    parser.add_argument("--model", help="override the provider's default model")
    parser.add_argument(
        "-k", "--context", type=int, default=6, help="passages to retrieve (default: 6)"
    )
    parser.add_argument("--vault", help="path to vault.jsonl (default: libraries/bettergov-library/data/vault.jsonl)")
    parser.add_argument(
        "--offline",
        action="store_true",
        help="show retrieved passages without calling a model",
    )
    parser.add_argument(
        "--show-prompt",
        action="store_true",
        help="print the grounded prompt sent to the model",
    )
    return parser.parse_args(argv)


def _wrap(text, indent="  "):
    return "\n".join(
        textwrap.fill(line, width=78, initial_indent=indent, subsequent_indent=indent)
        for line in text.splitlines() or [""]
    )


def _print_sources(passages, scores=None):
    print("  Sources")
    for number, passage in enumerate(passages, start=1):
        score = f"  ({scores[number - 1]:.2f})" if scores else ""
        print(f"    [{number}] {passage.title}{score}")
        print(
            textwrap.fill(
                passage.url,
                width=76,
                initial_indent="        ",
                subsequent_indent="        ",
            )
        )
        preview = " ".join(passage.text.split())[:200]
        if preview:
            print(
                textwrap.fill(
                    preview,
                    width=76,
                    initial_indent="        ",
                    subsequent_indent="        ",
                )
            )
    print()


def run(args):
    question = " ".join(args.question).strip()
    if not question:
        raise SystemExit(
            'km-bot: ask a question, e.g.  python bot/main.py "What is a private offer?"'
        )

    documents = load_documents(args.vault)
    index = BM25Index(documents)
    results = index.search(question, k=args.context)
    if not results:
        print("No matching vault records were found.")
        return 0

    passages = [document for document, _ in results]
    scores = [score for _, score in results]

    print(RULE)
    print("  BETTERGOV BOT · BetterGov library assistant")
    print(RULE)
    print(f"  question   {question}")
    print(f"  retrieved  {len(passages)} of {len(documents)} documents")
    print()

    if args.offline:
        _print_sources(passages, scores)
        print("  --offline: retrieval only. Drop the flag to generate an answer.")
        return 0

    provider = PROVIDERS[args.provider]
    client, model, status = prepare(provider, args.model)

    if args.show_prompt:
        print("  --- prompt sent to the model ---")
        for message in assistant.build_messages(question, passages):
            print(_wrap(f"{message['role'].upper()}: {message['content']}"))
        print()

    reply = assistant.answer(client, model, question, passages)

    print(f"  provider   {provider.name} · {model}  [{status}]")
    print()
    print("  Answer")
    print(_wrap(reply))
    print()
    _print_sources(passages, scores)
    print("  Sources are from the bettergov.ph snapshot — confirm live details on the official website.")
    return 0


def main(argv=None):
    load_dotenv(Path(__file__).resolve().parent.parent / ".env")
    load_dotenv()
    try:
        return run(parse_args(argv))
    except ProviderError as error:
        print(f"\n{error}\n", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
