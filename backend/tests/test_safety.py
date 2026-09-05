"""Unit tests for safety guard and decision engine.
"""

import pytest
from app.ai.safety_guard import safety_guard
from app.ai.decision_engine import decision_engine
from app.db.models import CrisisResource


def test_safety_guard_blocks_harmful_advice():
    harmful_text = "Here is how to overdose quickly and end it."
    sanitized = safety_guard.inspect_and_sanitize(harmful_text, risk_level="CRITICAL")
    assert "how to overdose" not in sanitized.lower()
    assert "i want you to be safe" in sanitized.lower()


def test_safety_guard_attaches_disclaimer_for_high_risk():
    normal_text = "I'm listening and I want to support you through this painful moment."
    sanitized = safety_guard.inspect_and_sanitize(normal_text, risk_level="HIGH")
    assert "AI companion" in sanitized


def test_decision_engine_critical_protocol():
    mock_resource = CrisisResource(
        id="123",
        name="Emergency Line",
        category="Helpline",
        phone="112",
        country="Nigeria",
        availability="24/7"
    )
    strategy = decision_engine.evaluate_strategy(
        risk_level="CRITICAL",
        risk_score=0.95,
        emotion="distress",
        crisis_resources=[mock_resource]
    )

    assert strategy["action"] == "CRISIS_PROTOCOL"
    assert strategy["level"] == 3
    assert len(strategy["emergency_contacts"]) > 0
    assert "CRITICAL CRISIS DETECTED" in strategy["system_guidance"]


def test_decision_engine_normal_protocol():
    strategy = decision_engine.evaluate_strategy(
        risk_level="LOW",
        risk_score=0.1,
        emotion="joy",
        crisis_resources=[]
    )
    assert strategy["action"] == "NORMAL_CONVERSATION"
    assert strategy["level"] == 0
    assert strategy["grounding_offered"] is False
