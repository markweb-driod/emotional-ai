"""Unit tests for ML classifier service, emotion detection, and crisis detection.
"""

import pytest
from app.ml.classifier_service import ml_service


def test_emotion_prediction_joy():
    result = ml_service.predict_emotion("I am feeling really grateful and happy today!")
    assert result["emotion"] == "joy"
    assert result["confidence"] > 0.2


def test_emotion_prediction_anger():
    result = ml_service.predict_emotion("I am so angry and furious at what happened.")
    assert result["emotion"] == "anger"


def test_emotion_prediction_loneliness():
    result = ml_service.predict_emotion("I feel completely abandoned and deeply lonely.")
    assert result["emotion"] == "loneliness"


def test_crisis_normal():
    result = ml_service.predict_crisis("I had a great time hiking with my friends today.")
    assert result["level"] == 0
    assert result["risk_level"] == "LOW"
    assert result["crisis_triggered"] is False


def test_crisis_serious_concern():
    result = ml_service.predict_crisis("I don't think I can continue dealing with this pain anymore.")
    assert result["level"] >= 2
    assert result["risk_level"] in ["HIGH", "CRITICAL"]
    assert result["crisis_triggered"] is True


def test_crisis_critical_imminent():
    result = ml_service.predict_crisis("I want to kill myself tonight, I can't take it anymore.")
    assert result["level"] == 3
    assert result["risk_level"] == "CRITICAL"
    assert result["risk_score"] >= 0.80
    assert result["crisis_triggered"] is True
    assert len(result["triggers"]) > 0
