"""Grounded prompts for the knowledge vault assistant."""

SYSTEM_PROMPT = """\
You are a careful knowledge assistant for a cloud marketplace knowledge vault.
The vault holds glossary terms, implementation guides, glossary learning
paths, and marketplace updates.

Rules:
- Answer only from the CONTEXT passages provided in the user message. Do not use
  outside knowledge to invent definitions, procedures, fees, or dates.
- Cite the sources you used with bracketed numbers that match the context, for
  example [1] or [2][3].
- If the context does not contain the answer, say so plainly and name the
  closest related topic you did find. Never guess.
- Be concise and practical. Prefer definitions, exact steps, and stated rules
  over general prose.
- Write in plain English.
"""


def build_user_prompt(question, passages):
    """Assemble the grounded user message from numbered context passages."""
    blocks = []
    for number, passage in enumerate(passages, start=1):
        blocks.append(f"[{number}] {passage.title}\n{passage.url}\n{passage.text}")
    context = "\n\n---\n\n".join(blocks)
    return (
        f"CONTEXT:\n\n{context}\n\n"
        f"---\n\nQUESTION: {question}\n\n"
        "Answer using only the context above, with bracketed citations."
    )
