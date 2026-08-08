"""
AwoVet Offline — Retrieval layer.

Deliberate design choice: TF-IDF (scikit-learn) rather than a neural
embedding model. Reasons:

  1. Zero download / zero extra RAM footprint on an 8 GB laptop that
     is already loading a quantized LLM — an embedding model is a
     second model competing for the same memory budget.
  2. Builds and rebuilds in milliseconds on a ~10-1000 document corpus;
     no GPU or ONNX runtime needed.
  3. Fully deterministic and inspectable, which matters for an
     auditable safety-relevant retrieval layer.

Trade-off: TF-IDF only captures lexical overlap, not semantic
similarity ("bloat" vs "distended abdomen" won't match). Documented
here as a known limitation — see docs/limitations.md. If profiler
RAM/time budget allows, swapping in a small sentence-transformer
(e.g. all-MiniLM-L6-v2, ~90MB) is a natural upgrade path; the
Retriever interface below is written so that swap doesn't touch
calling code.
"""

from dataclasses import dataclass
from typing import List, Optional
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


@dataclass
class RetrievedPassage:
    doc_id: str
    text: str
    source: str
    topic: str
    score: float


class Retriever:
    def __init__(self, documents: List[dict]):
        """
        documents: list of dicts with keys id, species, topic, text, source
        (same shape as knowledge/seed_documents.py entries)
        """
        self.documents = documents
        self._corpus = [d["text"] for d in documents]
        self._vectorizer = TfidfVectorizer(stop_words="english")
        if self._corpus:
            self._matrix = self._vectorizer.fit_transform(self._corpus)
        else:
            self._matrix = None

    def search(
        self,
        query: str,
        species: Optional[str] = None,
        top_k: int = 3,
        min_score: float = 0.05,
    ) -> List[RetrievedPassage]:
        """
        Retrieve the top_k most relevant passages for `query`.
        If `species` is given, filter to documents tagged with that
        species (or tagged "general") BEFORE ranking — this both
        improves relevance and shrinks the context fed to the LLM.
        """
        if self._matrix is None:
            return []

        candidate_idx = list(range(len(self.documents)))
        if species:
            candidate_idx = [
                i for i, d in enumerate(self.documents)
                if species in d["species"] or "general" in d["species"]
            ]
            if not candidate_idx:
                candidate_idx = list(range(len(self.documents)))  # fall back to full corpus

        query_vec = self._vectorizer.transform([query])
        sims = cosine_similarity(query_vec, self._matrix[candidate_idx])[0]

        ranked = sorted(zip(candidate_idx, sims), key=lambda x: x[1], reverse=True)
        results = []
        for idx, score in ranked[:top_k]:
            if score < min_score:
                continue
            d = self.documents[idx]
            results.append(
                RetrievedPassage(
                    doc_id=d["id"], text=d["text"], source=d["source"],
                    topic=d["topic"], score=float(score),
                )
            )
        return results


def format_context_for_prompt(passages: List[RetrievedPassage]) -> str:
    """
    Render retrieved passages as a short, citation-tagged context block
    to inject into the LLM prompt. Kept compact per the guide's
    'keep prompts and retrieved context short' optimization tactic.
    """
    if not passages:
        return "No matching reference material found in the local knowledge base."
    lines = []
    for p in passages:
        lines.append(f"[{p.doc_id}] {p.text} (Source: {p.source})")
    return "\n".join(lines)
