# ChainVerdict is not DocQ v2

Use this checklist in every PR and before publishing the README.

## Positioning

| If you catch yourself writing… | Rewrite to… |
|--------------------------------|-------------|
| “Ask questions over your PDFs” | “Run evaluation suites against a LangChain SUT” |
| “Chat UI with citations” | “Eval console with scores, taxonomy, and traces” |
| “RAG chatbot” | “RAG pipeline quality lab” |
| “Like DocQ but with LangChain” | “Complements DocQ: DocQ builds answers; ChainVerdict verdicts pipelines” |

## Hard rules

- [ ] Home screen is **Suite / Results / Taxonomy / Experiments / Setup**, not a chat thread
- [ ] Corpus is ChainVerdict’s **QA / GenAI policy** docs — not copied DocQ PDFs
- [ ] Golden file is `rag_eval_cases.json` (eval schema), not DocQ `eval/questions.json` clone
- [ ] README opens with LangChain + LangSmith + DeepEval, not “document Q&A”
- [ ] Demo script ends in: **metric fail → LangSmith inspect → taxonomy label**
- [ ] No feature work whose only purpose is “better chat UX”

## Portfolio sentence

> DocQ proves I can **build** RAG. ChainVerdict proves I can **test, trace, and gate** a LangChain RAG pipeline like an AI Test Engineer.
