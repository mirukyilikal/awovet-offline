"""
AwoVet Offline — Seed knowledge base.

These are STARTER entries only, written to demonstrate structure and
citation format. Before real use, every entry must be reviewed and
expanded by a qualified animal-health professional, per the guide's
own validation note (section: Sources and validation notes, #4).

Replace `source` with real citations (extension manuals, FAO/AU-IBAR
guidance, veterinary textbooks, Ministry of Agriculture materials)
before submission. Do not ship uncited veterinary content.

Each entry is one retrievable passage. Keep passages short (2-5
sentences) — the guide recommends short retrieved context to control
latency and token budget on constrained hardware.
"""

KNOWLEDGE_BASE = [
    {
        "id": "kb_diarrhea_small_ruminant_001",
        "species": ["goat", "sheep"],
        "topic": "diarrhea",
        "text": (
            "Diarrhea in goats and sheep, especially in young or recently "
            "moved animals, is commonly associated with parasitic "
            "gastroenteritis, coccidiosis, or bacterial enteritis. "
            "Watery or bloody diarrhea combined with weakness and even one "
            "death in a group should be treated as a possible outbreak "
            "until ruled out, particularly if animals were recently mixed "
            "with other herds."
        ),
        "source": "PLACEHOLDER — replace with cited extension/veterinary manual",
    },
    {
        "id": "kb_respiratory_cattle_001",
        "species": ["cattle"],
        "topic": "respiratory",
        "text": (
            "Respiratory illness in cattle presenting with coughing, nasal "
            "discharge, and difficulty breathing can range from mild viral "
            "infection to contagious bovine pleuropneumonia (CBPP), a "
            "notifiable disease in many regions. Difficulty breathing or "
            "rapid spread through a herd warrants urgent veterinary "
            "referral rather than home treatment."
        ),
        "source": "PLACEHOLDER — replace with cited extension/veterinary manual",
    },
    {
        "id": "kb_sudden_death_general_001",
        "species": ["cattle", "goat", "sheep"],
        "topic": "sudden_death",
        "text": (
            "Sudden death without prior signs of illness can indicate "
            "anthrax, blackleg, or other acute conditions, some of which "
            "are zoonotic. Carcasses should not be opened in the field. "
            "Isolate the carcass, avoid contact, and notify a veterinary "
            "officer immediately; sudden death events are typically "
            "reportable."
        ),
        "source": "PLACEHOLDER — replace with cited extension/veterinary manual",
    },
    {
        "id": "kb_poultry_respiratory_001",
        "species": ["poultry"],
        "topic": "respiratory",
        "text": (
            "Sudden high mortality in poultry combined with respiratory "
            "signs, swelling, or drop in egg production can indicate "
            "highly pathogenic avian influenza or Newcastle disease, both "
            "notifiable and both with zoonotic or trade implications. "
            "Report unusual poultry mortality promptly rather than "
            "treating symptomatically."
        ),
        "source": "PLACEHOLDER — replace with cited extension/veterinary manual",
    },
    {
        "id": "kb_abortion_reproductive_001",
        "species": ["cattle", "goat", "sheep"],
        "topic": "reproductive",
        "text": (
            "Abortion storms (multiple abortions in a short period) can "
            "indicate brucellosis or other zoonotic reproductive diseases. "
            "Handle aborted material and afterbirth with gloves, avoid "
            "contact with the mouth and eyes, and seek veterinary "
            "investigation particularly where more than one animal is "
            "affected."
        ),
        "source": "PLACEHOLDER — replace with cited extension/veterinary manual",
    },
    {
        "id": "kb_ticks_parasites_001",
        "species": ["cattle", "goat", "sheep"],
        "topic": "parasites",
        "text": (
            "Tick infestation can transmit East Coast fever, babesiosis, "
            "and anaplasmosis, presenting as fever, weakness, and sometimes "
            "neurological signs in advanced East Coast fever cases. Regular "
            "tick control and prompt attention to fever plus neurological "
            "signs are important; advanced neurological cases carry a poor "
            "prognosis without early treatment."
        ),
        "source": "PLACEHOLDER — replace with cited extension/veterinary manual",
    },
    {
        "id": "kb_wounds_general_001",
        "species": ["cattle", "goat", "sheep"],
        "topic": "wounds",
        "text": (
            "Clean wounds with clean water and mild antiseptic where "
            "available, keep flies off the wound area, and monitor for "
            "swelling, heat, or discharge indicating infection. Deep "
            "wounds, wounds near joints, or wounds with heavy swelling "
            "need veterinary attention rather than home treatment alone."
        ),
        "source": "PLACEHOLDER — replace with cited extension/veterinary manual",
    },
]
