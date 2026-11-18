"""Autonomous Clinical AI Agent (TherapeuticAgent).
Implements a ReAct (Reasoning + Action) execution loop:
1. Perception (ML Emotion & Risk triage)
2. Clinical Deliberation & Thought formulation
3. Agent Tool Invocation (Distortions, Grounding, Trajectory, Hotlines)
4. Context & Instruction Synthesis
5. Multi-Provider Generation (Gemini / OpenAI / Ollama / ReAct fallback)
6. Response Safety Guard Sanitization
7. Comprehensive Reasoning Trace Generation
"""

import os
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session

from app.core.config import settings
from app.ai.tools import (
    CognitiveDistortionDetectorTool,
    GroundingExerciseTool,
    MoodTrajectoryEvaluatorTool,
    CrisisDirectoryLookupTool
)
from app.ai.llm_provider import llm_provider
from app.ai.safety_guard import safety_guard


class TherapeuticAgent:
    def __init__(self):
        pass

    def run(
        self,
        db: Session,
        user_message: str,
        emotion: str,
        emotion_confidence: float,
        strategy: Dict[str, Any],
        conversation_history: Optional[List[Dict[str, Any]]] = None,
        country: str = "Nigeria"
    ) -> Dict[str, Any]:
        """Executes the agent deliberation and response synthesis loop."""
        risk_level = strategy.get("risk_level", "LOW")
        risk_score = strategy.get("risk_score", 0.0)

        # -------------------------------------------------------------
        # STEP 1: Tool Executions
        # -------------------------------------------------------------
        tools_invoked = []

        # Tool 1: Cognitive Distortion Analysis
        distortions = CognitiveDistortionDetectorTool.run(user_message)
        tools_invoked.append({
            "tool": "CognitiveDistortionDetector",
            "findings": [d["distortion"] for d in distortions] if distortions else ["None detected"]
        })

        # Tool 2: Somatic Grounding Tool Dispatcher
        grounding_plan = GroundingExerciseTool.run(emotion, risk_level)
        tools_invoked.append({
            "tool": "GroundingExerciseDispatcher",
            "selected_exercise": grounding_plan.get("exercise_type")
        })

        # Tool 3: Mood Trajectory Analysis
        trajectory = MoodTrajectoryEvaluatorTool.run(conversation_history or [])
        tools_invoked.append({
            "tool": "MoodTrajectoryEvaluator",
            "trend": trajectory.get("trend")
        })

        # Tool 4: Emergency Hotline Lookup (if moderate, high or critical)
        emergency_contacts = []
        if risk_level in ["MODERATE", "HIGH", "CRITICAL"]:
            emergency_contacts = CrisisDirectoryLookupTool.run(db, country=country, limit=3)
            tools_invoked.append({
                "tool": "CrisisDirectoryLookup",
                "retrieved_count": len(emergency_contacts)
            })

        # -------------------------------------------------------------
        # STEP 2: Clinical Deliberation & Thought Formulation (CoT)
        # -------------------------------------------------------------
        thought_parts = [
            f"Observed emotional state: {emotion.upper()} (confidence: {int(emotion_confidence * 100)}%).",
            f"Assessed crisis risk: {risk_level} (risk score: {risk_score}).",
            f"Conversation trajectory: {trajectory.get('trend')}."
        ]

        if distortions:
            distortion_names = ", ".join(d["distortion"] for d in distortions)
            thought_parts.append(f"Identified cognitive distortions: {distortion_names}.")
            reframing_notes = "; ".join(d["clinical_reframing_tip"] for d in distortions)
            thought_parts.append(f"Cognitive reframing goal: {reframing_notes}")
        else:
            thought_parts.append("Cognitive patterns appear grounded without acute distortions.")

        if risk_level == "CRITICAL":
            thought_parts.append(
                "CRITICAL CRISIS ALERT: High danger of imminent self-harm. Ordinary conversational chat MUST BE BYPASSED. "
                "Immediate empathetic containment, safety prioritization, and emergency helpline direction required."
            )
        elif risk_level == "HIGH":
            thought_parts.append(
                "High distress detected. Prioritize de-escalation, human outreach, and recommend somatic grounding."
            )
        elif risk_level == "MODERATE":
            thought_parts.append(
                f"Moderate emotional distress. Offer gentle validation, reflect feelings, and introduce {grounding_plan.get('exercise_type')}."
            )
        # Check if user's name has been shared or established
        has_name_established = False
        known_name = None
        for msg in (conversation_history or []):
            text_l = msg.get("content", "").lower()
            if msg.get("sender") == "user":
                for prefix in ["my name is ", "i am called ", "call me ", "i'm called ", "my name's "]:
                    if prefix in text_l:
                        parts = text_l.split(prefix)
                        if len(parts) > 1 and parts[1].strip():
                            known_name = parts[1].split()[0].strip(".,!?:;\"'").capitalize()
                            has_name_established = True
                            break
            if ("name or nickname" in text_l or "call you" in text_l) and msg.get("sender") == "assistant":
                has_name_established = True

        curr_text_l = user_message.lower()
        for prefix in ["my name is ", "i am called ", "call me ", "i'm called ", "my name's "]:
            if prefix in curr_text_l:
                parts = curr_text_l.split(prefix)
                if len(parts) > 1 and parts[1].strip():
                    known_name = parts[1].split()[0].strip(".,!?:;\"'").capitalize()
                    has_name_established = True
                    break

        if has_name_established and known_name:
            thought_parts.append(f"User identity: Known as {known_name}. Address user warmly by name.")
        elif not has_name_established and risk_level != "CRITICAL":
            thought_parts.append("Personalization: User's name is not yet established. Ask user what name or nickname they would like to be called, clarifying that sharing is completely optional if they prefer anonymity, to help personalize the conversation.")

        thought_process = " ".join(thought_parts)

        # -------------------------------------------------------------
        # STEP 3: Multi-Provider LLM Generation
        # -------------------------------------------------------------
        name_instruction = ""
        if not has_name_established and risk_level != "CRITICAL":
            name_instruction = (
                "Personalization Rule: Always ask what name or nickname the user would like you to call them. "
                "Explicitly clarify that sharing their name is completely optional and they are welcome to stay anonymous, "
                "but it helps make our conversation feel more personal and supportive. "
            )
        elif known_name:
            name_instruction = f"Personalization Rule: Address the user warmly by their name ({known_name}). "

        system_instruction = (
            "You are SereneMind, an empathetic, highly responsible Clinical AI Companion for emotional well-being. "
            "You provide active listening, non-judgmental validation, and gentle cognitive reframing. "
            f"User Emotional State: {emotion}. "
            f"Triage Risk Level: {risk_level}. "
            f"Agent Clinical Thought: {thought_process}. "
            f"Prescribed Coping Tool: {grounding_plan.get('action_prompt', '')}. "
            f"{name_instruction}"
            "Rules: Never give medical diagnoses, never prescribe medication, never give self-harm instructions. "
            "Keep replies compassionate, grounded, and concise (under 120 words)."
        )

        response_text = None
        provider_used = "Autonomous ReAct Clinical Agent"
        model_name = "Clinical ReAct Engine (Offline)"

        # Check primary provider configuration
        primary_provider = (os.getenv("PRIMARY_LLM_PROVIDER") or getattr(settings, "PRIMARY_LLM_PROVIDER", "gemini")).lower()
        gemini_key = os.getenv("GEMINI_API_KEY") or settings.GEMINI_API_KEY
        gemini_model = os.getenv("GEMINI_MODEL") or getattr(settings, "GEMINI_MODEL", "gemini-flash-lite-latest")
        openai_key = os.getenv("OPENAI_API_KEY") or settings.OPENAI_API_KEY
        openai_model = os.getenv("OPENAI_MODEL") or getattr(settings, "OPENAI_MODEL", "gpt-4o-mini")

        # 1. Primary: Google Gemini (if configured as primary or available)
        if primary_provider == "gemini" and gemini_key:
            try:
                response_text, actual_model = llm_provider.call_gemini(
                    api_key=gemini_key,
                    system_instruction=system_instruction,
                    user_message=user_message,
                    history=conversation_history,
                    model_name=gemini_model
                )
                provider_used = "Google Gemini"
                model_name = actual_model
            except Exception as e:
                print(f"[!] Gemini LLM invocation error (will try fallback): {e}")

        # 2. Secondary / Fallback: OpenAI
        if not response_text and openai_key:
            try:
                response_text = llm_provider.call_openai(
                    api_key=openai_key,
                    system_instruction=system_instruction,
                    user_message=user_message,
                    history=conversation_history,
                    model_name=openai_model
                )
                provider_used = "OpenAI"
                model_name = openai_model
            except Exception as e:
                print(f"[!] OpenAI LLM invocation error: {e}")

        # 3. Autonomous ReAct Agent Generation (Native Fallback)
        if not response_text:
            response_text = self._synthesize_agentic_reply(
                user_message=user_message,
                emotion=emotion,
                risk_level=risk_level,
                distortions=distortions,
                grounding_plan=grounding_plan,
                emergency_contacts=emergency_contacts,
                has_name_established=has_name_established,
                known_name=known_name
            )

        # -------------------------------------------------------------
        # STEP 4: Safety Guard Inspection
        # -------------------------------------------------------------
        sanitized_response = safety_guard.inspect_and_sanitize(response_text, risk_level)

        return {
            "response": sanitized_response,
            "agent_trace": {
                "thought_process": thought_process,
                "tools_invoked": tools_invoked,
                "cognitive_distortions": [d["distortion"] for d in distortions],
                "provider_used": provider_used,
                "model_name": model_name,
                "selected_grounding": grounding_plan.get("exercise_type")
            }
        }

    def _synthesize_agentic_reply(
        self,
        user_message: str,
        emotion: str,
        risk_level: str,
        distortions: List[Dict[str, str]],
        grounding_plan: Dict[str, Any],
        emergency_contacts: List[Dict[str, str]],
        has_name_established: bool = False,
        known_name: Optional[str] = None
    ) -> str:
        """Internal Autonomous ReAct Synthesis incorporating CBT reframing."""
        name_prompt = ""
        if not has_name_established and risk_level not in ["CRITICAL", "HIGH"]:
            name_prompt = " By the way, is there a name or nickname you would like me to call you? Sharing is completely optional if you prefer to remain anonymous, but it helps make our conversation feel more personal."
        greeting = f"Hi {known_name}, " if known_name else ""
        if risk_level == "CRITICAL":
            contact_str = ""
            if emergency_contacts:
                c = emergency_contacts[0]
                contact_str = f" For instance, you can reach {c['name']} immediately at {c['phone']}."
            return (
                "I hear how deeply you are hurting right now, and I want you to know that your presence and life truly matter. "
                "You do not have to carry this immense weight in silence or face tonight on your own. "
                f"Please pause and reach out to one of the emergency crisis helplines on your screen right now.{contact_str} "
                "There are caring professionals ready to listen and be with you. If you are in immediate danger, please call 112 or local emergency services."
            )

        if risk_level == "HIGH":
            reframing_prompt = ""
            if distortions:
                reframing_prompt = f" When pain feels absolute, it is easy to feel like things can never improve, but this acute storm can pass with support."
            return (
                f"It sounds like you are carrying an overwhelming amount of pain and emotional fatigue right now.{reframing_prompt} "
                "You don't have to resolve everything today. Would you be willing to speak with someone who cares about you or a counselor? "
                f"In this moment, let's take things one step at a time. {grounding_plan.get('action_prompt', '')}"
            )

        if risk_level == "MODERATE" or emotion in ["anxiety", "stress", "loneliness", "distress", "sadness"]:
            distortion_response = ""
            if distortions:
                d_name = distortions[0]["distortion"]
                if d_name == "Overgeneralization":
                    distortion_response = " Notice how words like 'nobody' or 'always' can make loneliness feel even more total than it is. Even right now, you are sharing this space with me."
                elif d_name == "Black-and-White Thinking":
                    distortion_response = " It is so easy to see things as total defeat when we are exhausted, but partial progress and rest are valid too."
                elif d_name == "Catastrophizing":
                    distortion_response = " When stress peaks, our minds often jump to the worst possibilities. Let's ground ourselves in what is right here."

            base_empathy = {
                "anxiety": "I can feel the tension and racing energy in what you described.",
                "stress": "That is a tremendous amount of pressure for any one person to juggle.",
                "loneliness": "Loneliness can feel like a heavy, silent ache that makes everything feel distant.",
                "sadness": "I am so sorry you are feeling down today. It takes courage to put sorrow into words.",
                "anger": "It is completely understandable to feel angry when your boundaries or fairness feel violated.",
            }.get(emotion, "I can sense the distress you are navigating right now.")

            return (
                f"{greeting}{base_empathy}{distortion_response} "
                f"{grounding_plan.get('action_prompt', '')} What is one small thing that could bring a little ease to your body right now?{name_prompt}"
            )

        if emotion == "joy":
            return (
                f"{greeting}That is wonderful! Taking the time to notice and celebrate uplifting moments strengthens emotional resilience. "
                f"What was the most meaningful part of that experience for you?{name_prompt}"
            )

        return (
            f"{greeting}Thank you for sharing that with me. I am here with you. "
            f"How has your day been treating you overall, and what would feel most helpful to talk about right now?{name_prompt}"
        )


therapeutic_agent = TherapeuticAgent()
