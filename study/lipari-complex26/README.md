# Lipari Complex26 — Pre-Course

Self-study prep for the **Complex26 summer school** (Lipari, starts **June 28, 2026**). Built June 8, 2026.

**Entry point:** open [`index.html`](index.html) in a browser. Everything is self-contained (no install, works offline at Lipari). Progress is saved in the browser via `localStorage`.

## What it is

A 6-chapter interactive pre-course taking a complete ML beginner from zero to following every lecture. Each chapter = plain-language theory + landmark papers + a 🎮 game (auto-graded quiz, **70% to pass** + Feynman "explain it back" challenge with reveal). Built for **conceptual understanding + reading code**, not writing it from scratch.

**Gated progression:** you must pass a chapter's quiz (70%) to unlock the next one — enforced even on direct URLs. **Open answers:** the Feynman textareas accept Italian (model answers stay in English for technical terms; paste your answer to Claude for real grading in Italian).

## 10-day plan (June 8–17)

| Days | Chapter | Maps to speaker |
|---|---|---|
| 1–2 | Ch0 Foundations: ML, vectors, embeddings | (bedrock) |
| 3–4 | Ch1 LLMs: tokens, training, fine-tuning | Silvestri |
| 5 | Ch2 RAG + GraphRAG | Silvestri |
| 6–7 | Ch3 Vector DBs: ANN, HNSW, compression | Esposito (Weaviate) |
| 8 | Ch4 Agents: tool use, multi-agent | Gullì (Google) |
| 9 | Ch5 Auditing agentic AI, risk, governance | Cotè & Pybus |
| 10 | Review — redo all Feynman games | — |

Thread: vectors → LLMs → RAG → vector DBs → agents → auditing agents.

## Files

- `index.html` — hub: 10-day plan + progress dashboard + reset
- `chapter-0.html` … `chapter-5.html` — the chapters
- `assets/course.css`, `assets/course.js` — shared styles + engine (tracking, quiz, Feynman)

Source for course content: the 5 speaker profile pages on `complex26.liparischool.it` (fetched June 8).
