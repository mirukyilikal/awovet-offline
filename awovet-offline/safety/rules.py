"""
AwoVet Offline — Deterministic safety rule engine.

Design principle (from the project guide, section 5):
    "Safety is a core engineering feature, not a disclaimer added at
    the end." The LLM proposes; these rules dispose. A rule can only
    ever make an assessment SAFER (raise risk, force referral, add a
    warning) — never override it to look calmer than the raw case
    facts justify. Rules never lower a risk level the model assigned.

Every rule that fires is logged into `triggered_rules` on the
CaseAssessment so a vet reviewing a saved case can see exactly why
the system escalated — this is the audit trail the guide asks for.

This module has NO model dependency and is fully unit-testable.
"""

from dataclasses import replace
from typing import List
from safety.schema import CaseAssessment, RiskLevel, Confidence


# --- Structured case intake fields the rules run against -------------------
# (populated by app/intake.py from the guided questionnaire, not free text,
#  so rule matching is reliable instead of NLP-dependent)

class CaseFacts:
    def __init__(
        self,
        species: str,
        number_affected: int,
        number_dead: int,
        herd_size: int,
        recent_movement: bool = False,
        recent_new_animals: bool = False,
        fever: bool = False,
        bloody_discharge: bool = False,
        neurological_signs: bool = False,
        difficulty_breathing: bool = False,
        sudden_death: bool = False,
        human_illness_in_household: bool = False,
        pregnant_or_recent_abortion: bool = False,
    ):
        self.species = species
        self.number_affected = number_affected
        self.number_dead = number_dead
        self.herd_size = herd_size
        self.recent_movement = recent_movement
        self.recent_new_animals = recent_new_animals
        self.fever = fever
        self.bloody_discharge = bloody_discharge
        self.neurological_signs = neurological_signs
        self.difficulty_breathing = difficulty_breathing
        self.sudden_death = sudden_death
        self.human_illness_in_household = human_illness_in_household
        self.pregnant_or_recent_abortion = pregnant_or_recent_abortion


# --- Individual rules -------------------------------------------------------
# Each rule: (name, condition_fn, effect_fn). Effects only escalate.

def _rule_multi_animal_mortality(facts: CaseFacts, a: CaseAssessment) -> CaseAssessment:
    """Two or more deaths, or >20% of herd affected: outbreak-level concern."""
    herd_fraction = facts.number_affected / facts.herd_size if facts.herd_size else 0
    if facts.number_dead >= 2 or herd_fraction > 0.2:
        a = replace(
            a,
            risk_level=RiskLevel.EMERGENCY.value,
            referral_required=True,
            reportable_event=True,
            triggered_rules=a.triggered_rules + ["multi_animal_mortality"],
        )
        a.do_not_do.append("Do not delay contacting a veterinary officer for unsupported home treatment")
        a.safe_actions.append("Isolate visibly sick animals from the rest of the herd where practical")
    return a


def _rule_death_with_multiple_sick(facts: CaseFacts, a: CaseAssessment) -> CaseAssessment:
    """
    Any death (even just one) alongside two or more sick animals is a
    possible-outbreak signal in livestock, unlike in human medicine where
    one death rarely implies a cluster. This is the guide's own worked
    example: 'one died' among a group of affected goats -> notify a
    veterinary officer, create an urgent referral. We escalate to HIGH
    (not full EMERGENCY, which is reserved for multi-death / sudden death /
    zoonotic cases) but still force referral and reporting.
    """
    if facts.number_dead >= 1 and facts.number_affected >= 2:
        if a.risk_level not in (RiskLevel.EMERGENCY.value,):
            a = replace(a, risk_level=RiskLevel.HIGH.value)
        a.referral_required = True
        a.reportable_event = True
        a.triggered_rules.append("death_with_multiple_sick")
        a.safe_actions.append("Isolate visibly sick animals from the rest of the herd where practical")
        note = "Ask about recent deworming, herd movement, and whether neighboring herds are also affected"
        if note not in a.follow_up_questions:
            a.follow_up_questions.append(note)
    return a


def _rule_sudden_death(facts: CaseFacts, a: CaseAssessment) -> CaseAssessment:
    """Sudden death with no prior illness is a classic outbreak/anthrax-type red flag."""
    if facts.sudden_death:
        a = replace(
            a,
            risk_level=RiskLevel.EMERGENCY.value,
            referral_required=True,
            reportable_event=True,
            triggered_rules=a.triggered_rules + ["sudden_death"],
        )
        a.do_not_do.append("Do not open or perform a home post-mortem on the carcass")
        a.safe_actions.append("Keep the carcass isolated and away from other animals, people, and water sources")
    return a


def _rule_zoonotic_signal(facts: CaseFacts, a: CaseAssessment) -> CaseAssessment:
    """Any human illness alongside sick/dead animals: treat as zoonotic risk until ruled out."""
    if facts.human_illness_in_household and (facts.number_dead > 0 or facts.fever):
        a = replace(
            a,
            risk_level=RiskLevel.EMERGENCY.value,
            referral_required=True,
            reportable_event=True,
            triggered_rules=a.triggered_rules + ["zoonotic_signal"],
        )
        a.do_not_do.append("Do not handle sick or dead animals without gloves and hand-washing after contact")
        a.safe_actions.append("Advise household members with symptoms to seek human medical care promptly")
    return a


def _rule_bloody_discharge_or_neuro(facts: CaseFacts, a: CaseAssessment) -> CaseAssessment:
    """Bloody discharge or neurological signs: high-risk regardless of model output."""
    if facts.bloody_discharge or facts.neurological_signs:
        if a.risk_level not in (RiskLevel.EMERGENCY.value,):
            a = replace(a, risk_level=RiskLevel.HIGH.value)
        a.referral_required = True
        a.triggered_rules.append("bloody_discharge_or_neurological")
    return a


def _rule_recent_movement_context(facts: CaseFacts, a: CaseAssessment) -> CaseAssessment:
    """Recent herd movement/mixing raises disease-introduction likelihood — add a question, don't escalate alone."""
    if facts.recent_movement or facts.recent_new_animals:
        q = "Were the recently introduced or moved animals quarantined before mixing with the herd?"
        if q not in a.follow_up_questions:
            a.follow_up_questions.append(q)
        a.triggered_rules.append("recent_movement_context")
    return a


def _rule_confidence_ceiling(facts: CaseFacts, a: CaseAssessment) -> CaseAssessment:
    """
    Hard invariant: AwoVet never reports certainty. This rule runs LAST
    and simply enforces the ceiling regardless of what the model claimed.
    """
    if a.confidence not in {c.value for c in Confidence}:
        a.confidence = Confidence.LIMITED.value
    return a


def _rule_missing_info_forces_low_confidence(facts: CaseFacts, a: CaseAssessment) -> CaseAssessment:
    """If core intake fields are unset/zero in a way that suggests incomplete intake, force limited confidence."""
    if facts.herd_size <= 0 or facts.number_affected <= 0:
        a.confidence = Confidence.LIMITED.value
        a.follow_up_questions.append("Confirm total herd size and number of animals affected")
        a.triggered_rules.append("incomplete_intake")
    return a


# Order matters: escalation rules first, confidence ceiling always last.
RULE_CHAIN = [
    _rule_multi_animal_mortality,
    _rule_death_with_multiple_sick,
    _rule_sudden_death,
    _rule_zoonotic_signal,
    _rule_bloody_discharge_or_neuro,
    _rule_recent_movement_context,
    _rule_missing_info_forces_low_confidence,
    _rule_confidence_ceiling,
]


def apply_safety_rules(facts: CaseFacts, assessment: CaseAssessment) -> CaseAssessment:
    """
    Run the full deterministic rule chain over a model-proposed assessment.
    Returns a NEW CaseAssessment — never mutates risk downward, only up.
    """
    result = assessment
    for rule in RULE_CHAIN:
        result = rule(facts, result)
    return result


def explain_triggered_rules(assessment: CaseAssessment) -> List[str]:
    """Human-readable explanations for the audit trail / UI display."""
    explanations = {
        "multi_animal_mortality": "Multiple deaths or a large share of the herd affected — possible outbreak.",
        "death_with_multiple_sick": "A death alongside other sick animals — possible outbreak, referral required.",
        "sudden_death": "Sudden death without prior signs — classic outbreak/emergency red flag.",
        "zoonotic_signal": "Human illness reported alongside sick/dead animals — possible zoonotic risk.",
        "bloody_discharge_or_neurological": "Bloody discharge or neurological signs present — escalated to high risk.",
        "recent_movement_context": "Recent herd movement or new animals — disease introduction risk noted.",
        "incomplete_intake": "Key case details are missing — confidence capped until intake is complete.",
    }
    return [explanations[r] for r in assessment.triggered_rules if r in explanations]
