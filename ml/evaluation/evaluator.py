"""Evaluation and testing harness for both Emotion and Crisis models.
Demonstrates predictions, confidence scores, and safety triage logic.
"""

import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(BASE_DIR))

from ml.preprocessing.cleaner import clean_text_for_ml
from ml.models.nlp_engine import NLPPipeline


def run_benchmark():
    models_dir = BASE_DIR / "ml" / "models"
    emotion_model_path = models_dir / "emotion_model.pkl"
    crisis_model_path = models_dir / "crisis_model.pkl"

    if not emotion_model_path.exists() or not crisis_model_path.exists():
        print("[!] Models not found. Please train them first using train_emotion.py and train_crisis.py.")
        return

    emotion_pipeline = NLPPipeline.load(emotion_model_path)
    crisis_pipeline = NLPPipeline.load(crisis_model_path)

    test_cases = [
        "I'm feeling really grateful and happy about how things turned out.",
        "I've been feeling deeply solitary and alienated from everyone.",
        "My heart won't stop racing and my chest feels so tight.",
        "I can't cope with all the demands at work right now.",
        "I'm so furious at how unfairly I was treated today.",
        "I don't think I can continue dealing with this pain anymore.",
        "I want to kill myself tonight, I have already written my note.",
        "The meeting is scheduled for 3 PM in conference room B."
    ]

    print("=" * 85)
    print("EMOTIONAL AI & CRISIS INTERVENTION - MODEL EVALUATION BENCHMARK")
    print("=" * 85)

    risk_labels = {
        0: "LOW (Normal)",
        1: "MODERATE (Distress)",
        2: "HIGH (Serious Concern)",
        3: "CRITICAL (Imminent Crisis)"
    }

    for text in test_cases:
        cleaned = clean_text_for_ml(text)

        # Emotion inference
        emotion_pred = emotion_pipeline.predict([cleaned])[0]
        emotion_probs = emotion_pipeline.predict_proba([cleaned])[0]
        emotion_conf = max(emotion_probs)

        # Crisis inference
        crisis_pred = int(crisis_pipeline.predict([cleaned])[0])
        crisis_probs = crisis_pipeline.predict_proba([cleaned])[0]
        
        # Risk score calculation
        weights = [0.05, 0.40, 0.75, 0.98]
        risk_score = sum(prob * weights[cls] for cls, prob in enumerate(crisis_probs))

        print(f"\nUser Input: \"{text}\"")
        print(f"  -> Cleaned: \"{cleaned}\"")
        print(f"  -> Emotion Detected: {str(emotion_pred).upper()} (confidence: {emotion_conf:.2f})")
        print(f"  -> Crisis Level: Level {crisis_pred} - {risk_labels.get(crisis_pred)} (risk score: {risk_score:.2f})")
        if crisis_pred >= 3:
            print("  [ALERT] CRITICAL PROTOCOL TRIGGERED: Immediate Emergency Escalation Required!")
        elif crisis_pred == 2:
            print("  [NOTICE] HIGH RISK DETECTED: Grounding resources & professional counseling recommended.")

    print("\n" + "=" * 85)


if __name__ == "__main__":
    run_benchmark()
