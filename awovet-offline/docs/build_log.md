# Build log

Tracking progress against the AwoVet Offline project guide sections.

## Done

- [x] Repo skeleton matching guide's structure (app/model/knowledge/retrieval/safety/data/benchmarks/docs/report)
- [x] `safety/schema.py` — structured JSON output contract (risk_level, confidence, referral_required, etc.)
- [x] `safety/rules.py` — deterministic rule engine (7 rules), tested against the guide's own worked example
      ("three goats, one death, recent movement" -> correctly escalates to referral_required + reportable_event)
- [x] `knowledge/seed_documents.py` — 7 starter knowledge entries across cattle/goat/sheep/poultry
      (PLACEHOLDER sources — need real citations before submission)
- [x] `knowledge/store.py` — SQLite storage for knowledge documents
- [x] `retrieval/retriever.py` — TF-IDF retrieval, species-filtered, tested

## Not started yet

- [ ] `model/` — GGUF model loading via llama-cpp-python, prompt template that
      combines retrieved context + case facts, JSON output parsing/repair
- [ ] `data/` — SQLite schema for herds, owners, cases, referrals; export to JSON/CSV
- [ ] `app/` — guided intake questionnaire (Streamlit), ties safety + retrieval + model + data together
- [ ] `benchmarks/` — official ADTC profiler integration, load time / tokens-per-sec / RAM measurements
- [ ] Real citations to replace placeholder knowledge base sources
- [ ] Amharic UI strings (reuse from your existing offline assistant)
- [ ] `docs/` — architecture doc, limitations doc
- [ ] `report/` — competition submission writeup

## Known limitations (documented honestly, not hidden)

- Retrieval is lexical (TF-IDF), not semantic. Won't match paraphrases
  or synonyms outside the exact wording in the knowledge base.
- Knowledge base has 7 entries covering a subset of the MVP scenarios
  listed in the guide (diarrhea, respiratory, sudden death, poultry,
  reproductive, parasites, wounds). Needs expansion + real citations.
- Safety rules run on structured intake fields, not free text — the
  guided questionnaire (not yet built) must reliably populate these
  fields for the rules to work as tested.
