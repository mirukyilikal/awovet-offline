# AwoVet Offline

An on-device livestock-health copilot for Ethiopian field workers.
Africa Deep Tech Challenge 2026 submission — fully offline, runs on an
8 GB laptop, no cloud dependency.

**Status: early build.** Safety rules and retrieval layer are built and
tested. Model layer, case database, and UI are not yet built. See
`docs/build_log.md` for what's done.

## Get this running on your machine

You need Python 3.10+ installed. Everything below runs from a normal
terminal (PowerShell on Windows, Terminal on Mac).

### 1. Get the code onto your machine

If this folder was shared as a zip: unzip it anywhere, e.g.
`C:\Users\<you>\Projects\awovet-offline` or `~/Projects/awovet-offline`.

If you're pushing this to GitHub instead: create a new repo called
`awovet-offline`, then from inside this folder:

```
git init
git add .
git commit -m "Initial safety + retrieval layer"
git branch -M main
git remote add origin https://github.com/<your-username>/awovet-offline.git
git push -u origin main
```

### 2. Create a virtual environment

```
cd awovet-offline
python -m venv venv
```

Activate it:
- Windows (PowerShell): `venv\Scripts\Activate.ps1`
- Windows (cmd): `venv\Scripts\activate.bat`
- Mac/Linux: `source venv/bin/activate`

### 3. Install dependencies

```
pip install -r requirements.txt
```

### 4. Run the tests — this confirms everything works before you build anything on top

```
python benchmarks/test_safety_rules.py
python benchmarks/test_retrieval.py
```

You should see `7 passed, 0 failed` and `3 passed, 0 failed`.

## What to do next

This build currently has two working, tested pieces:

- **`safety/`** — deterministic triage rules (no AI involved, pure Python)
- **`knowledge/` + `retrieval/`** — cited knowledge base + search over it

It does **not yet** have: a language model wired in, a case database, or
a user interface. Those come next. See `docs/build_log.md` for the plan.

## Before this can be submitted

The knowledge base entries in `knowledge/seed_documents.py` are
**placeholders** — they demonstrate the structure but are not cited
from real veterinary sources yet. This must be fixed by pulling real
citations from extension manuals, FAO/AU-IBAR guidance, or textbooks
before submission. Do not ship uncited veterinary content.
