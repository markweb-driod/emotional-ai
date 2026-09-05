"""Clinical AI Agent Tools.
Provides structured tools for the TherapeuticAgent:
- Cognitive Distortion Detection (CBT analysis)
- Somatic Grounding Tool Dispatcher
- Mood Trajectory Tracking
- Emergency Hotline Lookup
"""

import re
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from app.db.models import CrisisResource


COGNITIVE_DISTORTIONS = [
    {
        "name": "Catastrophizing",
        "regex": re.compile(r"\b(everything\s+is\s+ruined|end\s+of\s+the\s+world|worst\s+thing\s+ever|never\s+recover|disaster)\b", re.IGNORECASE),
        "reframing": "Encourage the user to examine the worst-case vs realistic probabilities and focus on what they can influence right now."
    },
    {
        "name": "Black-and-White Thinking",
        "regex": re.compile(r"\b(always\s+fail|never\s+succeed|total\s+failure|completely\s+useless|all\s+or\s+nothing)\b", re.IGNORECASE),
        "reframing": "Help the user explore middle-ground nuances between extremes and celebrate small partial successes."
    },
    {
        "name": "Overgeneralization",
        "regex": re.compile(r"\b(nobody\s+(cares|likes|understands)|everyone\s+hates|no\s+one\s+ever|always\s+happens\s+to\s+me)\b", re.IGNORECASE),
        "reframing": "Gently question absolute terms ('nobody', 'always') by recalling specific exceptions or caring people in their life."
    },
    {
        "name": "Emotional Reasoning",
        "regex": re.compile(r"\b(feel\s+like\s+a\s+(burden|loser|failure)|feel\s+hopeless\s+so\s+it\s+must\s+be)\b", re.IGNORECASE),
        "reframing": "Validate that the feeling is real and heavy, while distinguishing subjective emotions from objective facts."
    },
    {
        "name": "Rigid 'Should' Statements",
        "regex": re.compile(r"\b(i\s+should\s+be\s+stronger|i\s+must\s+not\s+cry|i\s+ought\s+to\s+have\s+known)\b", re.IGNORECASE),
        "reframing": "Invite self-compassion, reminding the user that holding unrealistic expectations creates unnecessary guilt."
    }
]


class CognitiveDistortionDetectorTool:
    """Agent Tool: Detects cognitive distortions from user text based on Cognitive Behavioral Therapy."""
    @staticmethod
    def run(text: str) -> List[Dict[str, str]]:
        detected = []
        for dist in COGNITIVE_DISTORTIONS:
            match = dist["regex"].search(text)
            if match:
                detected.append({
                    "distortion": dist["name"],
                    "matched_phrase": match.group(0),
                    "clinical_reframing_tip": dist["reframing"]
                })
        return detected


class GroundingExerciseTool:
    """Agent Tool: Selects somatic grounding exercises tailored to the user's emotional state."""
    @staticmethod
    def run(emotion: str, risk_level: str) -> Dict[str, Any]:
        if risk_level in ["CRITICAL", "HIGH"] or emotion in ["anxiety", "panic", "fear"]:
            return {
                "exercise_type": "Box Breathing Visualizer",
                "cadence": "4-4-4-4 (Inhale 4s, Hold 4s, Exhale 4s, Hold 4s)",
                "mechanism": "Stimulates the vagus nerve and activates the parasympathetic calming response.",
                "action_prompt": "Let's take a slow breath together: Inhale for 4 seconds... hold for 4... exhale for 4."
            }
        elif emotion in ["distress", "stress", "loneliness", "sadness"]:
            return {
                "exercise_type": "5-4-3-2-1 Sensory Grounding",
                "steps": [
                    "5 things you can see around the room",
                    "4 things you can physically touch",
                    "3 things you can hear",
                    "2 things you can smell",
                    "1 positive statement about yourself"
                ],
                "mechanism": "Engages external sensory pathways to disrupt racing thoughts and cognitive spirals.",
                "action_prompt": "Can you name 3 physical objects you can see around you right now?"
            }
        return {
            "exercise_type": "Mindful Reflection",
            "action_prompt": "Take a moment to pause and appreciate your awareness today."
        }


class MoodTrajectoryEvaluatorTool:
    """Agent Tool: Evaluates whether emotional momentum is escalating or stabilizing across recent turns."""
    @staticmethod
    def run(past_messages: List[Dict[str, Any]]) -> Dict[str, Any]:
        if not past_messages:
            return {"trend": "Initial Session", "trajectory_risk": "Stable"}

        user_emotions = [
            m.get("emotion") for m in past_messages if m.get("sender") == "user" and m.get("emotion")
        ]

        high_distress_emotions = {"distress", "fear", "anxiety", "sadness"}
        distress_count = sum(1 for e in user_emotions[-3:] if e in high_distress_emotions)

        if distress_count >= 2:
            return {
                "trend": "Persistent Emotional Distress",
                "trajectory_risk": "Elevated",
                "clinical_advice": "Focus heavily on containment, de-escalation, and validation."
            }
        elif any(e == "joy" for e in user_emotions[-2:]):
            return {
                "trend": "Positive Stabilization",
                "trajectory_risk": "Low",
                "clinical_advice": "Reinforce positive coping and mindful gratitude."
            }
        return {
            "trend": "Neutral / Steady",
            "trajectory_risk": "Low-Moderate",
            "clinical_advice": "Maintain reflective listening."
        }


class CrisisDirectoryLookupTool:
    """Agent Tool: Retrieves verified emergency resources for the user's location."""
    @staticmethod
    def run(db: Session, country: str = "Nigeria", limit: int = 3) -> List[Dict[str, str]]:
        query = db.query(CrisisResource).filter(CrisisResource.is_verified == True)
        if country:
            query = query.filter(CrisisResource.country.ilike(f"%{country}%"))
        resources = query.limit(limit).all()
        return [
            {
                "name": r.name,
                "category": r.category,
                "phone": r.phone,
                "country": r.country,
                "availability": r.availability,
                "description": r.description or ""
            }
            for r in resources
        ]
