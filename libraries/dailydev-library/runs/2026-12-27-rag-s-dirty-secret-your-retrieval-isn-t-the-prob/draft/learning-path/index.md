# Learning path — RAG's dirty secret: your retrieval isn't the problem, your prompt is.

**Audience:** Public · **Persona:** AI engineer · **Estimated time:** 21 minutes · **Concepts:** 4
**Starts from:** [RAG's dirty secret: your retrieval isn't the problem, your prompt is.](https://daily.dev/posts/rag-s-dirty-secret-your-retrieval-isn-t-the-problem-your-prompt-is--wuhmq5xaw) · AI Agents · 2026-09-29
**Outcome:** Use the “RAG's dirty secret: your retrieval isn't the problem, your prompt is.” post to choose the right next step as an AI engineer.

## What you'll be able to do

By the end, you'll be able to:

- Describe what the “RAG's dirty secret: your retrieval isn't the problem, your prompt is.” post argues and who it is for.
- Identify 3 key concepts: Retrieval-Augmented Generation (RAG), Large Language Models (LLMs), Prompt Engineering.
- Apply the post to a task for an AI engineer by naming one idea to try next.

## How this path works

Start with what this post covers, get ready, work through the source's own steps or key ideas, then check the concepts and apply it to a task for an AI engineer. Each step ends with a short check. Finish with the [knowledge check](/updates/2026-12-27-rag-s-dirty-secret-your-retrieval-isn-t-the-prob/quiz/).

## Steps

### 1. See what this post covers

**What this post covers.** Building a RAG assistant over dozens of scraped company pages revealed that the real source of hallucinations wasn't retrieval quality but the system prompt. Retrieval and chunking were fine, yet the model kept confidently answering out-of-scope questions or inventing plausible-looking URLs. The fix was rewriting the prompt to give the model explicit, repeated permission to say 'I don't know' when context didn't fully answer a question, which improved accuracy far more than any retrieval tuning. The broader claim: much RAG hallucination stems from never instructing the model on what to do when context is insufficient, not from bad data.

**Why it matters.** Skim the summary, keep the original daily.dev post open for examples and links, and note which idea fits your current project.

**Check your understanding.** In one sentence, say who this post is for and what it covers. Compare with the overview above.

### 2. Get ready to read

**Before you read.**

- Skim the summary, keep the original daily.dev post open for examples and links, and note which idea fits your current project.

**Pause and check.** Name what you will check first in the post and why. Compare with the list above.

### 3. Key idea 1

**Key idea.** Everyone talks about RAG failures as a retrieval problem — bad chunking, wrong embeddings, weak re-ranking. Fix the retrieval, fix the hallucination.

**Pause and check.** Summarize key idea 1 in your own words. Compare your sentence with the key idea above.

### 4. Key idea 2

**Key idea.** Retrieval and chunking were fine, yet the model kept confidently answering out-of-scope questions or inventing plausible-looking URLs.

**Pause and check.** Summarize key idea 2 in your own words. Compare your sentence with the key idea above.

### 5. Key idea 3

**Key idea.** The fix was rewriting the prompt to give the model explicit, repeated permission to say 'I don't know' when context didn't fully answer a question, which improved accuracy far more than any retrieval tuning.

**Pause and check.** Summarize key idea 3 in your own words. Compare your sentence with the key idea above.

### 6. Concepts to know

- **Retrieval-Augmented Generation (RAG)** — Retrieval-augmented generation: retrieving source passages first, then giving them to a model to answer from. [Full reference](/glossary/rag/)
- **Large Language Models (LLMs)** — Large language models: models trained on text to predict and generate language for answers, code, and actions. [Full reference](/glossary/llm/)
- **Prompt Engineering** — Writing and testing instructions so a language model produces reliable, grounded output. [Full reference](/glossary/prompt-engineering/)
- **Retrieval** — Finding the most relevant passages from a collection before asking a model to answer or act. [Full reference](/glossary/retrieval/)

**Pause and check.** Pick one concept and explain how it connects to “RAG's dirty secret: your retrieval isn't the problem, your prompt is.”.

### 7. Apply it to your work

**Your task.** You are helping an AI engineer apply “RAG's dirty secret: your retrieval isn't the problem, your prompt is.”. Using the post, name one idea you can try in their current project and the concept it connects to. Compare your answer with the Summary and Key points sections of the source post.

**Next step.** Take the [knowledge check](/updates/2026-12-27-rag-s-dirty-secret-your-retrieval-isn-t-the-prob/quiz/) to check what you remember. Revisit any step where you had to look back.

## Continue

- [Instructional material](/updates/2026-12-27-rag-s-dirty-secret-your-retrieval-isn-t-the-prob/instructional-material/)
- [Knowledge check](/updates/2026-12-27-rag-s-dirty-secret-your-retrieval-isn-t-the-prob/quiz/)
