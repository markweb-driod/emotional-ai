"""Response Generator Module.
Integrates with external LLMs when configured, and provides an offline
evidence-based therapeutic conversational engine (using CBT principles and active listening).
"""

import os
from typing import List, Dict, Any, Optional
import random
from app.core.config import settings
from app.ai.safety_guard import safety_guard


class ResponseGenerator:
    def __init__(self):
        self.openai_key = settings.OPENAI_API_KEY
        self.gemini_key = settings.GEMINI_API_KEY

    def generate_response(
        self,
        user_message: str,
        emotion: str,
        confidence: float,
        strategy: Dict[str, Any],
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> str:
        """Generates appropriate response based on risk level and detected emotional state."""

        # 1. Attempt external LLM if configured
        if self.openai_key:
            try:
                response = self._call_openai(user_message, emotion, strategy, conversation_history)
                return safety_guard.inspect_and_sanitize(response, strategy["risk_level"])
            except Exception as e:
                print(f"[!] OpenAI API call error, falling back to internal engine: {e}")

        # 2. Local Therapeutic Engine (Clinical CBT / De-escalation Matrix)
        raw_response = self._generate_therapeutic_reply(user_message, emotion, strategy)
        return safety_guard.inspect_and_sanitize(raw_response, strategy["risk_level"])

    def _call_openai(
        self,
        user_message: str,
        emotion: str,
        strategy: Dict[str, Any],
        history: Optional[List[Dict[str, str]]]
    ) -> str:
        import requests
        headers = {
            "Authorization": f"Bearer {self.openai_key}",
            "Content-Type": "application/json"
        }
        system_content = (
            "You are an empathetic, responsible AI companion for emotional well-being. "
            f"Current User Emotional State: {emotion}. "
            f"Risk Level: {strategy['risk_level']}. "
            f"Guidance Directive: {strategy.get('system_guidance', '')}. "
            "Never give medical prescriptions or suicide methods. Keep responses warm, concise, and focused on user safety."
        )
        messages = [{"role": "system", "content": system_content}]
        if history:
            for item in history[-6:]:
                messages.append({"role": item["sender"], "content": item["content"]})
        messages.append({"role": "user", "content": user_message})

        payload = {
            "model": "gpt-3.5-turbo",
            "messages": messages,
            "max_tokens": 250,
            "temperature": 0.7
        }
        res = requests.post("https://api.openai.com/v1/chat/completions", headers=headers, json=payload, timeout=10)
        res.raise_for_status()
        return res.json()["choices"][0]["message"]["content"].strip()

    def _generate_therapeutic_reply(
        self,
        user_message: str,
        emotion: str,
        strategy: Dict[str, Any]
    ) -> str:
        risk_level = strategy["risk_level"]

        # Level 3: CRITICAL (Imminent Crisis Protocol)
        if risk_level == "CRITICAL":
            critical_responses = [
                (
                    "I hear how deeply you are hurting right now, and I want you to know that your life and your presence matter. "
                    "You do not have to carry this terrible weight in silence or go through tonight alone. "
                    "Please, right now, take a breath and reach out to one of the crisis helplines on your screen. "
                    "There are compassionate people trained to listen and stay with you without any judgment. "
                    "If you are in immediate physical danger, please call 112 (Nigeria) or your local emergency number."
                ),
                (
                    "I am so glad you reached out, but I am very concerned about your safety right now. "
                    "Please pause for a moment. You deserve support, care, and safety through this acute distress. "
                    "I strongly urge you to call a crisis line immediately—they are confidential, free, and open 24/7. "
                    "Please don't face this alone. Reach out to someone who can be with you right now."
                )
            ]
            return random.choice(critical_responses)

        # Level 2: HIGH (Serious Concern)
        if risk_level == "HIGH":
            high_responses = [
                (
                    "It sounds like things have become overwhelmingly painful and exhausting for you. "
                    "When pain reaches that level, it's completely natural to feel drained, but please remember there is help. "
                    "You don't have to figure everything out today. Would you be willing to talk with a trusted friend, family member, or a support counselor? "
                    "I have also shared verified support contacts above that you can reach out to anytime."
                ),
                (
                    "Thank you for being open and sharing what you are going through. "
                    "It takes courage to express such deep sorrow and exhaustion. Please know that you are not invisible, and your feelings are heard. "
                    "Take things one breath at a time right now. Have you considered speaking with someone you trust or contacting a helpline counselor today?"
                )
            ]
            return random.choice(high_responses)

        # Level 1: MODERATE (Emotional Distress / Coping)
        if risk_level == "MODERATE" or emotion in ["sadness", "anxiety", "stress", "loneliness", "fear", "distress"]:
            if emotion == "anxiety":
                return (
                    "I can hear how anxious and keyed-up your mind feels right now. Anxiety has a way of making everything feel urgent and overwhelming. "
                    "Let's slow things down together. Try placing both feet flat on the floor, relaxing your shoulders, and taking a slow breath in for 4 seconds, then out for 4 seconds. "
                    "What is one specific thought that feels most intense right now?"
                )
            elif emotion == "stress":
                return (
                    "It sounds like you are carrying a massive amount of pressure on your shoulders. When deadlines and demands pile up, burnout can feel suffocating. "
                    "Remember that taking care of your mental well-being is not a waste of time—it's essential. "
                    "If you could set aside just one small task for today to give yourself room to breathe, what could that be?"
                )
            elif emotion == "loneliness":
                return (
                    "Loneliness can be such a quiet, heavy ache, and it can feel like nobody truly sees what you are going through. "
                    "I am here with you in this space. Even when connection feels far away, you have worth and dignity. "
                    "Is there a favorite activity, comforting space, or someone you used to enjoy talking with that comes to mind?"
                )
            elif emotion == "anger":
                return (
                    "It is completely understandable to feel angry when you feel wronged or unheard. Anger is often a signal that a boundary has been crossed. "
                    "Giving yourself space to acknowledge that frustration without judging yourself is important. "
                    "What happened that felt most unfair or frustrating to you?"
                )
            elif emotion == "sadness":
                return (
                    "I'm really sorry you are feeling so down today. Sadness can feel like a heavy weight that makes even simple things feel challenging. "
                    "It is okay to not be okay right now, and you don't have to force yourself to smile. "
                    "I'm here to listen if you'd like to tell me more about what's on your mind."
                )
            else:
                return (
                    "I can sense the distress in what you're experiencing. You don't have to hold it all inside. "
                    "Whenever you feel ready, take your time and share as much or as little as you'd like. I'm right here with you."
                )

        # Level 0: LOW / POSITIVE / NEUTRAL
        if emotion == "joy":
            return (
                "That is wonderful to hear! It sounds like something truly positive and uplifting happened. "
                "Celebrating these moments and allowing yourself to savor positive emotions is great for your emotional well-being. "
                "What was the best part of it for you?"
            )
        else:
            return (
                "I hear you, and thank you for sharing that with me. "
                "How are you feeling overall today, and is there anything specific on your mind you'd like to explore or talk through?"
            )


response_generator = ResponseGenerator()
