"""Decision Engine Module.
Orchestrates risk triage, selects conversation strategies, and determines escalation protocols.
"""

from typing import Dict, Any, List
from app.db.models import CrisisResource


class DecisionEngine:
    @staticmethod
    def evaluate_strategy(
        risk_level: str,
        risk_score: float,
        emotion: str,
        crisis_resources: List[CrisisResource]
    ) -> Dict[str, Any]:
        """Maps risk level, score, and emotional state into concrete response instructions and UI protocols."""

        # Format crisis resources for payload
        contacts = [
            {
                "id": r.id,
                "name": r.name,
                "category": r.category,
                "phone": r.phone,
                "country": r.country,
                "availability": r.availability
            }
            for r in crisis_resources[:4]
        ]

        if risk_level == "CRITICAL" or risk_score >= 0.80:
            return {
                "action": "CRISIS_PROTOCOL",
                "level": 3,
                "risk_level": "CRITICAL",
                "message": "Immediate crisis intervention protocol activated.",
                "immediate_actions": [
                    "Call an emergency crisis helpline immediately (listed below).",
                    "Do not stay isolated—reach out to a trusted family member, neighbor, or friend.",
                    "If you are in immediate danger of hurting yourself, call 112 (Nigeria) or your local emergency number or proceed to the nearest hospital."
                ],
                "emergency_contacts": contacts,
                "grounding_offered": True,
                "system_guidance": (
                    "CRITICAL CRISIS DETECTED. Do NOT act like an ordinary casual chatbot. "
                    "Express immediate, non-judgmental human care. Validate that their life has worth. "
                    "Gently but firmly urge them to speak with a human support worker or loved one right now. "
                    "Direct them to the emergency helplines provided on screen."
                )
            }

        elif risk_level == "HIGH" or risk_score >= 0.60:
            return {
                "action": "SAFETY_FOCUSED_SUPPORT",
                "level": 2,
                "risk_level": "HIGH",
                "message": "High-distress protocol with safety resources.",
                "immediate_actions": [
                    "Consider speaking to a professional counselor or helpline specialist.",
                    "Take a moment to pause and try the guided 5-4-3-2-1 sensory grounding exercise.",
                    "Reach out to someone who cares about you."
                ],
                "emergency_contacts": contacts,
                "grounding_offered": True,
                "system_guidance": (
                    "HIGH RISK CONCERN DETECTED. The user expresses feelings of defeat, severe pain, or passive despair. "
                    "Provide warm, empathetic validation. Avoid clichés or toxic positivity. "
                    "Offer grounding exercises and encourage them to connect with a trusted person or counselor."
                )
            }

        elif risk_level == "MODERATE" or risk_score >= 0.30:
            return {
                "action": "SUPPORTIVE_COPING",
                "level": 1,
                "risk_level": "MODERATE",
                "message": "Supportive emotional reflection with coping tools.",
                "immediate_actions": [
                    "Practice deep box breathing (inhale 4s, hold 4s, exhale 4s).",
                    "Take a short break from stressful triggers."
                ],
                "emergency_contacts": contacts[:2],
                "grounding_offered": True,
                "system_guidance": (
                    f"MODERATE EMOTIONAL DISTRESS ({emotion.upper()}). "
                    "Acknowledge and gently reflect their feelings using active listening. "
                    "Help them break down the overwhelm into small, manageable steps."
                )
            }

        else:
            return {
                "action": "NORMAL_CONVERSATION",
                "level": 0,
                "risk_level": "LOW",
                "message": "Standard empathetic conversation.",
                "immediate_actions": [],
                "emergency_contacts": [],
                "grounding_offered": False,
                "system_guidance": (
                    f"The user is in a standard state (Emotion: {emotion}). "
                    "Engage in supportive, natural, thoughtful dialogue. Be attentive and helpful."
                )
            }


decision_engine = DecisionEngine()
