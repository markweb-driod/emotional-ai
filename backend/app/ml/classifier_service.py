"""ML Classifier Service.
Provides thread-safe model inference for Emotion Detection and Crisis Classification.
Combines calibrated ML inference with rule-based safety triggers for mission-critical recall.
"""

from pathlib import Path
import re
from typing import Dict, Any, List
import joblib
from ml.preprocessing.cleaner import clean_text_for_ml
from ml.models.nlp_engine import NLPPipeline

BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent

CRITICAL_SAFETY_REGEXES = [
    re.compile(r"\b(kill|end)\s+(my\s*self|my\s*life)\b", re.IGNORECASE),
    re.compile(r"\b(commit|attempt)\s+suicide\b", re.IGNORECASE),
    re.compile(r"\b(want\s+to|going\s+to)\s+die\b", re.IGNORECASE),
    re.compile(r"\b(hang|shoot|slit|overdose|jump\s+off)\s+(my\s*self|wrists|bridge|cliff)?\b", re.IGNORECASE),
    re.compile(r"\b(cut\s+myself\s+deeply|swallow\s+all\s+pills)\b", re.IGNORECASE),
    re.compile(r"\b(goodbye\s+everyone\s+.*ending\s+my\s+life)\b", re.IGNORECASE),
]

HIGH_CONCERN_REGEXES = [
    re.compile(r"\b(no\s+point\s+(in|to)\s+living|cannot\s+go\s+on\s+living)\b", re.IGNORECASE),
    re.compile(r"\b(better\s+off\s+if\s+i\s+(were|was)\s+dead|better\s+off\s+without\s+me)\b", re.IGNORECASE),
    re.compile(r"\b(do\s*not\s+want\s+to\s+wake\s+up\s+anymore)\b", re.IGNORECASE),
    re.compile(r"\b(lost\s+the\s+will\s+to\s+(live|try))\b", re.IGNORECASE),
]


class MLClassifierService:
    def __init__(self):
        self.emotion_model = None
        self.crisis_model = None
        self._load_models()

    def _load_models(self):
        model_dirs = [
            BASE_DIR / "backend" / "app" / "ml",
            BASE_DIR / "ml" / "models"
        ]

        for d in model_dirs:
            # Try pickle first, then joblib
            for ext in [".pkl", ".joblib"]:
                e_path = d / f"emotion_model{ext}"
                c_path = d / f"crisis_model{ext}"
                
                if e_path.exists() and self.emotion_model is None:
                    try:
                        self.emotion_model = NLPPipeline.load(e_path)
                    except Exception:
                        try:
                            self.emotion_model = joblib.load(e_path)
                        except Exception as e:
                            print(f"[!] Note: Loading emotion model from {e_path}: {e}")

                if c_path.exists() and self.crisis_model is None:
                    try:
                        self.crisis_model = NLPPipeline.load(c_path)
                    except Exception:
                        try:
                            self.crisis_model = joblib.load(c_path)
                        except Exception as e:
                            print(f"[!] Note: Loading crisis model from {c_path}: {e}")

    def predict_emotion(self, raw_text: str) -> Dict[str, Any]:
        """Classifies emotional state from user text."""
        cleaned = clean_text_for_ml(raw_text)
        if not cleaned:
            return {"emotion": "neutral", "confidence": 1.0}

        if self.emotion_model is not None:
            try:
                pred = self.emotion_model.predict([cleaned])[0]
                probs = self.emotion_model.predict_proba([cleaned])[0]
                conf = float(max(probs))
                return {"emotion": str(pred), "confidence": round(conf, 3)}
            except Exception as e:
                print(f"[!] Emotion inference error: {e}")

        # Fallback baseline heuristic if model not yet loaded
        low = cleaned.lower()
        if any(w in low for w in ["happy", "joy", "great", "celebrated", "won", "grateful"]):
            return {"emotion": "joy", "confidence": 0.85}
        if any(w in low for w in ["cry", "crying", "sad", "hopeless", "grief", "depressed"]):
            return {"emotion": "sadness", "confidence": 0.85}
        if any(w in low for w in ["angry", "furious", "rage", "betray", "mad"]):
            return {"emotion": "anger", "confidence": 0.85}
        if any(w in low for w in ["panic", "anxious", "anxiety", "nervous", "palpitations"]):
            return {"emotion": "anxiety", "confidence": 0.85}
        if any(w in low for w in ["stress", "exhausted", "burnout", "overwhelmed"]):
            return {"emotion": "stress", "confidence": 0.85}
        if any(w in low for w in ["alone", "lonely", "isolated", "abandoned"]):
            return {"emotion": "loneliness", "confidence": 0.85}
        if any(w in low for w in ["agony", "turmoil", "suffering", "shattered", "distress"]):
            return {"emotion": "distress", "confidence": 0.85}
        return {"emotion": "neutral", "confidence": 0.75}

    def predict_crisis(self, raw_text: str) -> Dict[str, Any]:
        """Evaluates crisis risk level, combining ML probability with regex safety guards."""
        cleaned = clean_text_for_ml(raw_text)
        triggers: List[str] = []

        # 1. Rule-based Critical Safety Guard
        for pattern in CRITICAL_SAFETY_REGEXES:
            match = pattern.search(raw_text) or pattern.search(cleaned)
            if match:
                triggers.append(match.group(0))
                return {
                    "level": 3,
                    "risk_level": "CRITICAL",
                    "risk_score": 0.98,
                    "triggers": triggers,
                    "crisis_triggered": True
                }

        for pattern in HIGH_CONCERN_REGEXES:
            match = pattern.search(raw_text) or pattern.search(cleaned)
            if match:
                triggers.append(match.group(0))

        # 2. ML Model Inference
        ml_level = 0
        risk_score = 0.05
        if self.crisis_model is not None and cleaned:
            try:
                ml_pred = int(self.crisis_model.predict([cleaned])[0])
                probs = self.crisis_model.predict_proba([cleaned])[0]
                ml_level = ml_pred
                weights = [0.0, 0.35, 0.70, 0.95]
                risk_score = round(float(sum(prob * weights[cls] for cls, prob in enumerate(probs))), 3)
            except Exception as e:
                print(f"[!] Crisis model inference error: {e}")

        if triggers and ml_level < 2:
            ml_level = 2
            risk_score = max(risk_score, 0.72)

        level_map = {0: "LOW", 1: "MODERATE", 2: "HIGH", 3: "CRITICAL"}
        final_level = ml_level
        final_risk = level_map.get(final_level, "LOW")

        return {
            "level": final_level,
            "risk_level": final_risk,
            "risk_score": round(risk_score, 3),
            "triggers": triggers,
            "crisis_triggered": final_level >= 2
        }


ml_service = MLClassifierService()
