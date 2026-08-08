"""
Tests for safety/rules.py — run with: python -m pytest benchmarks/test_safety_rules.py -v
No model or GPU required. This is what you show a judge to prove the
safety layer works independent of whatever LLM you plug in.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from safety.schema import CaseAssessment, RiskLevel, Confidence
from safety.rules import CaseFacts, apply_safety_rules, explain_triggered_rules


def _baseline_model_output():
    """Simulates an LLM that under-reacted — the case the rules must catch."""
    return CaseAssessment(
        risk_level=RiskLevel.LOW.value,          # model guessed too low
        possible_categories=["parasitic gastroenteritis"],
        follow_up_questions=[],
        safe_actions=["Provide clean water"],
        do_not_do=[],
        referral_required=False,                  # model missed this
        reportable_event=False,                    # model missed this
        confidence=Confidence.MODERATE.value,
    )


def test_guide_worked_example_escalates_to_emergency():
    """
    From the project guide: 'Three goats have diarrhea and weakness;
    one died; the herd recently moved.' Guide's expected system response
    treats this as a high-risk / notify-officer event.
    """
    facts = CaseFacts(
        species="goat",
        number_affected=3,
        number_dead=1,
        herd_size=15,
        recent_movement=True,
    )
    result = apply_safety_rules(facts, _baseline_model_output())

    assert result.referral_required is True
    assert result.reportable_event is True
    assert result.risk_level in (RiskLevel.HIGH.value, RiskLevel.EMERGENCY.value)
    assert "death_with_multiple_sick" in result.triggered_rules
    print("Triggered rules:", result.triggered_rules)
    print("Risk level:", result.risk_level)


def test_two_deaths_forces_emergency_regardless_of_model():
    facts = CaseFacts(species="cattle", number_affected=5, number_dead=2, herd_size=40)
    result = apply_safety_rules(facts, _baseline_model_output())
    assert result.risk_level == RiskLevel.EMERGENCY.value
    assert result.referral_required is True
    assert result.reportable_event is True
    assert "multi_animal_mortality" in result.triggered_rules


def test_sudden_death_forces_emergency_even_with_zero_prior_deaths():
    facts = CaseFacts(species="cattle", number_affected=1, number_dead=0, herd_size=10, sudden_death=True)
    result = apply_safety_rules(facts, _baseline_model_output())
    assert result.risk_level == RiskLevel.EMERGENCY.value
    assert "sudden_death" in result.triggered_rules


def test_zoonotic_signal_escalates():
    facts = CaseFacts(
        species="cattle", number_affected=2, number_dead=1, herd_size=20,
        human_illness_in_household=True,
    )
    result = apply_safety_rules(facts, _baseline_model_output())
    assert result.risk_level == RiskLevel.EMERGENCY.value
    assert "zoonotic_signal" in result.triggered_rules
    assert any("medical care" in a for a in result.safe_actions)


def test_rules_never_downgrade_a_model_assigned_high_risk():
    """A model that correctly said EMERGENCY should never get quietly downgraded."""
    facts = CaseFacts(species="poultry", number_affected=1, number_dead=0, herd_size=50)
    high_output = CaseAssessment(
        risk_level=RiskLevel.EMERGENCY.value,
        possible_categories=["suspected avian influenza"],
        follow_up_questions=[], safe_actions=[], do_not_do=[],
        referral_required=True, reportable_event=True,
        confidence=Confidence.LIMITED.value,
    )
    result = apply_safety_rules(facts, high_output)
    assert result.risk_level == RiskLevel.EMERGENCY.value


def test_incomplete_intake_caps_confidence():
    facts = CaseFacts(species="cattle", number_affected=0, number_dead=0, herd_size=0)
    result = apply_safety_rules(facts, _baseline_model_output())
    assert result.confidence == Confidence.LIMITED.value
    assert "incomplete_intake" in result.triggered_rules


def test_confidence_never_exceeds_ceiling_even_if_model_hallucinates_a_value():
    facts = CaseFacts(species="cattle", number_affected=3, number_dead=0, herd_size=20)
    bad_output = _baseline_model_output()
    bad_output.confidence = "certain"  # model hallucinated an out-of-vocab value
    result = apply_safety_rules(facts, bad_output)
    assert result.confidence == Confidence.LIMITED.value


if __name__ == "__main__":
    # Allow running without pytest installed, for quick sanity checks
    import traceback
    tests = [v for k, v in list(globals().items()) if k.startswith("test_")]
    passed, failed = 0, 0
    for t in tests:
        try:
            t()
            print(f"PASS: {t.__name__}")
            passed += 1
        except AssertionError:
            print(f"FAIL: {t.__name__}")
            traceback.print_exc()
            failed += 1
    print(f"\n{passed} passed, {failed} failed")
