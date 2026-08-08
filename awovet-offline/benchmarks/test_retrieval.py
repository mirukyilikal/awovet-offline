import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from knowledge.store import get_connection, seed_if_empty, fetch_all_documents
from retrieval.retriever import Retriever, format_context_for_prompt


def test_retrieval_finds_relevant_passage_for_guide_example():
    conn = get_connection(db_path=":memory:")
    n = seed_if_empty(conn)
    print(f"Seeded {n} knowledge documents")

    docs = fetch_all_documents(conn)
    retriever = Retriever(docs)

    # The guide's own worked example query
    query = "goats diarrhea weakness died herd recently moved"
    results = retriever.search(query, species="goat", top_k=3)

    print(f"\nQuery: {query!r}")
    for r in results:
        print(f"  [{r.score:.3f}] {r.doc_id} ({r.topic})")

    assert len(results) > 0, "Expected at least one retrieved passage"
    assert results[0].doc_id == "kb_diarrhea_small_ruminant_001", (
        f"Expected diarrhea doc to rank first, got {results[0].doc_id}"
    )

    print("\n--- Formatted prompt context ---")
    print(format_context_for_prompt(results))


def test_species_filter_excludes_irrelevant_species_docs():
    conn = get_connection(db_path=":memory:")
    seed_if_empty(conn)
    docs = fetch_all_documents(conn)
    retriever = Retriever(docs)

    # Poultry query should not surface the cattle-only CBPP passage
    results = retriever.search("sudden death drop in egg production", species="poultry", top_k=3)
    doc_ids = [r.doc_id for r in results]
    print(f"\nPoultry query results: {doc_ids}")
    assert "kb_respiratory_cattle_001" not in doc_ids


def test_empty_corpus_returns_no_results_without_crashing():
    retriever = Retriever([])
    results = retriever.search("anything", top_k=3)
    assert results == []


if __name__ == "__main__":
    import traceback
    tests = [v for k, v in list(globals().items()) if k.startswith("test_")]
    passed, failed = 0, 0
    for t in tests:
        try:
            t()
            print(f"\nPASS: {t.__name__}\n{'-'*50}")
            passed += 1
        except AssertionError:
            print(f"\nFAIL: {t.__name__}")
            traceback.print_exc()
            failed += 1
    print(f"\n{passed} passed, {failed} failed")
