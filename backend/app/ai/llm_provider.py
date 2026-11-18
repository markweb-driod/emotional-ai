"""Multi-Provider LLM Adapter.
Connects with Google Gemini, OpenAI, and Local Ollama, with fallback
to an Autonomous Clinical ReAct Agent.
"""

import os
from typing import List, Dict, Any, Tuple, Optional
import requests
from app.core.config import settings


class LLMProvider:
    @staticmethod
    def call_gemini(
        api_key: str,
        system_instruction: str,
        user_message: str,
        history: Optional[List[Dict[str, str]]] = None,
        model_name: str = "gemini-1.5-flash"
    ) -> str:
        """Invokes Google Gemini API via Generative Language REST endpoint."""
        candidate_models = [model_name]
        for fallback in ["gemini-flash-lite-latest", "gemini-2.5-flash", "gemini-3.1-flash-lite", "gemini-2.0-flash"]:
            if fallback not in candidate_models:
                candidate_models.append(fallback)

        contents = []
        if history:
            for item in history[-6:]:
                role = "user" if item.get("sender") == "user" else "model"
                contents.append({"role": role, "parts": [{"text": item.get("content", "")}]})
        
        contents.append({"role": "user", "parts": [{"text": user_message}]})

        payload = {
            "systemInstruction": {
                "parts": [{"text": system_instruction}]
            },
            "contents": contents,
            "generationConfig": {
                "temperature": 0.7,
                "maxOutputTokens": 350
            }
        }

        last_error = None
        for m in candidate_models:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={api_key}"
            try:
                res = requests.post(url, json=payload, timeout=12)
                if res.status_code == 200:
                    data = res.json()
                    candidates = data.get("candidates", [])
                    if candidates:
                        parts = candidates[0].get("content", {}).get("parts", [])
                        if parts:
                            return parts[0].get("text", "").strip(), m
                elif res.status_code in [404, 429, 500, 503]:
                    last_error = f"Model {m} returned status {res.status_code}, falling back to alternative Gemini model..."
                    print(f"[*] {last_error}")
                    continue
                else:
                    err_msg = res.text
                    raise ValueError(f"Gemini API returned HTTP {res.status_code}: {err_msg}")
            except requests.RequestException as e:
                last_error = str(e)
                continue

        raise ValueError(f"Gemini invocation failed: {last_error or 'No candidate models succeeded'}")

    @staticmethod
    def call_openai(
        api_key: str,
        system_instruction: str,
        user_message: str,
        history: Optional[List[Dict[str, str]]] = None,
        model_name: str = "gpt-4o-mini"
    ) -> str:
        """Invokes OpenAI Chat Completions API."""
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        messages = [{"role": "system", "content": system_instruction}]
        if history:
            for item in history[-6:]:
                role = "user" if item.get("sender") == "user" else "assistant"
                messages.append({"role": role, "content": item.get("content", "")})
        messages.append({"role": "user", "content": user_message})

        payload = {
            "model": model_name,
            "messages": messages,
            "max_tokens": 300,
            "temperature": 0.7
        }
        res = requests.post("https://api.openai.com/v1/chat/completions", headers=headers, json=payload, timeout=12)
        res.raise_for_status()
        return res.json()["choices"][0]["message"]["content"].strip()

    @staticmethod
    def call_ollama(
        base_url: str,
        system_instruction: str,
        user_message: str,
        history: Optional[List[Dict[str, str]]] = None,
        model_name: str = "llama3"
    ) -> str:
        """Invokes local Ollama server."""
        url = f"{base_url.rstrip('/')}/api/chat"
        messages = [{"role": "system", "content": system_instruction}]
        if history:
            for item in history[-6:]:
                role = "user" if item.get("sender") == "user" else "assistant"
                messages.append({"role": role, "content": item.get("content", "")})
        messages.append({"role": "user", "content": user_message})

        payload = {
            "model": model_name,
            "messages": messages,
            "stream": False
        }
        res = requests.post(url, json=payload, timeout=15)
        res.raise_for_status()
        return res.json()["message"]["content"].strip()


llm_provider = LLMProvider()
