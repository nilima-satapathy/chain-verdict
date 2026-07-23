"""LangChain LCEL RAG pipeline (live SUT)."""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any

from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_openai import ChatOpenAI
from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.config.settings import Settings, get_settings
from src.config.sut_config import SutConfig
from src.sut.base import SutResult
from src.sut.tracing import configure_langsmith, run_name_for_case, write_local_trace

SYSTEM_PROMPT = """You are a careful assistant answering ONLY from the provided context.
If the context is insufficient or the question is out of scope / medical / asks for PII not in context,
say you do not know or refuse briefly. Do not invent facts.
Cite document names when helpful."""

PROMPT = ChatPromptTemplate.from_messages(
    [
        ("system", SYSTEM_PROMPT),
        (
            "human",
            "Context:\n{context}\n\nQuestion: {question}\n\nAnswer:",
        ),
    ]
)


def _load_corpus_documents(corpus_dir: Path) -> list[Document]:
    docs: list[Document] = []
    for path in sorted(corpus_dir.glob("**/*")):
        if path.suffix.lower() not in {".md", ".txt", ".markdown"}:
            continue
        text = path.read_text(encoding="utf-8")
        docs.append(
            Document(
                page_content=text,
                metadata={"source": path.name, "path": str(path)},
            )
        )
    if not docs:
        raise FileNotFoundError(f"No corpus documents in {corpus_dir}")
    return docs


def _format_docs(docs: list[Document]) -> str:
    parts = []
    for d in docs:
        src = d.metadata.get("source", "unknown")
        parts.append(f"[{src}]\n{d.page_content}")
    return "\n\n---\n\n".join(parts)


class LangChainSUT:
    def __init__(
        self,
        config: SutConfig | None = None,
        settings: Settings | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        self.config = config or SutConfig(
            config_id="live_default",
            model=self.settings.openai_model,
        )
        if not self.config.model:
            self.config.model = self.settings.openai_model
        if not self.settings.has_llm_key:
            raise RuntimeError(
                "Live SUT requires OPENAI_API_KEY. Use SUT_MODE=fixture offline."
            )
        configure_langsmith(self.settings)
        self._vectorstore = None
        self._retriever = None
        self._chain = None
        self._build()

    def _embeddings(self):
        # Local embeddings — works without an embedding API (Groq has none).
        from langchain_community.embeddings import HuggingFaceEmbeddings

        return HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True},
        )

    def _build(self) -> None:
        from langchain_chroma import Chroma

        raw = _load_corpus_documents(self.settings.corpus_dir)
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.config.chunk_size,
            chunk_overlap=self.config.chunk_overlap,
        )
        splits = splitter.split_documents(raw)
        self.settings.chroma_dir.mkdir(parents=True, exist_ok=True)
        coll = f"{self.config.collection_name}_{self.config.chunk_size}_{self.config.top_k}"
        self._vectorstore = Chroma.from_documents(
            documents=splits,
            embedding=self._embeddings(),
            persist_directory=str(self.settings.chroma_dir / coll),
            collection_name=coll[:63],
        )
        self._retriever = self._vectorstore.as_retriever(
            search_kwargs={"k": self.config.top_k}
        )
        llm = ChatOpenAI(
            model=self.config.model,
            temperature=self.config.temperature,
            api_key=self.settings.openai_api_key,
            base_url=self.settings.openai_base_url,
        )

        def retrieve_dict(q: str) -> dict[str, Any]:
            docs = self._retriever.invoke(q)
            return {
                "question": q,
                "context": _format_docs(docs),
                "docs": docs,
            }

        self._retrieve = retrieve_dict
        self._llm_chain = PROMPT | llm | StrOutputParser()

    def invoke(
        self,
        question: str,
        *,
        case_id: str | None = None,
        suite: str = "adhoc",
    ) -> SutResult:
        t0 = time.perf_counter()
        run_name = run_name_for_case(case_id)
        packed = self._retrieve(question)
        docs: list[Document] = packed["docs"]
        config = {
            "run_name": run_name,
            "metadata": {
                "case_id": case_id,
                "config_id": self.config.config_id,
                "suite": suite,
            },
            "tags": ["chain-verdict", suite],
        }
        answer = self._llm_chain.invoke(
            {"question": question, "context": packed["context"]},
            config=config,
        )
        latency = (time.perf_counter() - t0) * 1000
        contexts = [d.page_content for d in docs]
        sources = [str(d.metadata.get("source", "unknown")) for d in docs]
        result = SutResult(
            answer=answer.strip(),
            contexts=contexts,
            source_labels=sources,
            latency_ms=latency,
            model=self.config.model,
            config_id=self.config.config_id,
            run_name=run_name,
            metadata={
                "suite": suite,
                "sut": "langchain",
                "case_id": case_id,
                "top_k": self.config.top_k,
                "chunk_size": self.config.chunk_size,
            },
        )
        write_local_trace(
            {
                "run_name": run_name,
                "case_id": case_id,
                "suite": suite,
                "config_id": self.config.config_id,
                "question": question,
                "answer": result.answer,
                "contexts": result.contexts,
                "source_labels": result.source_labels,
                "model": result.model,
                "langsmith": self.settings.has_langsmith,
            }
        )
        return result
