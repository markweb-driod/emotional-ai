"""Unit tests for Autonomous Clinical AI Agent and tools.
"""

import pytest
from app.ai.tools import (
    CognitiveDistortionDetectorTool,
    GroundingExerciseTool,
    MoodTrajectoryEvaluatorTool
)
from app.ai.agent import therapeutic_agent
from app.ai.decision_engine import decision_engine
from app.db.session import SessionLocal


def test_cognitive_distortion_detector():
    # Test Catastrophizing
    res = CognitiveDistortionDetectorTool.run("I failed this quiz, everything is ruined and it is a complete disaster.")
    assert len(res) > 0
    assert any(d["distortion"] == "Catastrophizing" for d in res)

    # Test Overgeneralization
    res2 = CognitiveDistortionDetectorTool.run("Nobody cares about what I go through.")
    assert len(res2) > 0
    assert any(d["distortion"] == "Overgeneralization" for d in res2)


def test_grounding_tool():
    res = GroundingExerciseTool.run(emotion="anxiety", risk_level="HIGH")
    assert res["exercise_type"] == "Box Breathing Visualizer"

    res2 = GroundingExerciseTool.run(emotion="loneliness", risk_level="MODERATE")
    assert res2["exercise_type"] == "5-4-3-2-1 Sensory Grounding"


def test_mood_trajectory_tool():
    past = [
        {"sender": "user", "emotion": "distress"},
        {"sender": "assistant", "content": "..."},
        {"sender": "user", "emotion": "anxiety"},
    ]
    res = MoodTrajectoryEvaluatorTool.run(past)
    assert res["trajectory_risk"] == "Elevated"


def test_therapeutic_agent_react_execution():
    db = SessionLocal()
    try:
        strategy = decision_engine.evaluate_strategy(
            risk_level="MODERATE",
            risk_score=0.45,
            emotion="loneliness",
            crisis_resources=[]
        )

        agent_output = therapeutic_agent.run(
            db=db,
            user_message="Nobody cares about me and I feel completely alone.",
            emotion="loneliness",
            emotion_confidence=0.88,
            strategy=strategy,
            conversation_history=[],
            country="Nigeria"
        )

        assert "response" in agent_output
        assert len(agent_output["response"]) > 20
        trace = agent_output["agent_trace"]
        assert "thought_process" in trace
        assert "Overgeneralization" in trace["cognitive_distortions"]
        assert len(trace["tools_invoked"]) >= 3
        assert "Autonomous ReAct" in trace["provider_used"]
    finally:
        db.close()
