"""Pure-Python lexical top-k retriever (no sentence-transformers / torch).

Used when HuggingFace embeddings cannot load (e.g. Windows App Control).
"""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import Any

from langchain_core.documents import Document

_TOKEN = re.compile(r"[a-z0-9_]+", re.I)


def _tokenize(text: str) -> list[str]:
    return [t.lower() for t in _TOKEN.findall(text) if len(t) > 1]


class LexicalRetriever:
    """TF-style scoring over in-memory chunks."""

    def __init__(self, documents: list[Document], k: int = 3) -> None:
        self.k = k
        self.documents = documents
        self._doc_tokens: list[Counter[str]] = [
            Counter(_tokenize(d.page_content)) for d in documents
        ]
        df: Counter[str] = Counter()
        for tok in self._doc_tokens:
            for t in tok:
                df[t] += 1
        self._df = df
        self._n = max(len(documents), 1)

    def invoke(self, query: str) -> list[Document]:
        q = Counter(_tokenize(query))
        if not q:
            return self.documents[: self.k]

        scored: list[tuple[float, int]] = []
        for i, dtok in enumerate(self._doc_tokens):
            score = 0.0
            for t, qf in q.items():
                if t not in dtok:
                    continue
                idf = math.log((1 + self._n) / (1 + self._df[t])) + 1.0
                score += qf * dtok[t] * idf
            # light boost if source name tokens match
            src = str(self.documents[i].metadata.get("source", "")).lower()
            for t in q:
                if t in src:
                    score += 0.5
            scored.append((score, i))
        scored.sort(key=lambda x: x[0], reverse=True)
        top = [self.documents[i] for s, i in scored[: self.k] if s > 0]
        if not top:
            top = [self.documents[i] for _, i in scored[: self.k]]
        return top

    def as_retriever(self, search_kwargs: dict[str, Any] | None = None) -> "LexicalRetriever":
        if search_kwargs and "k" in search_kwargs:
            self.k = int(search_kwargs["k"])
        return self
