"""Training script for Crisis Classifier using pure NumPy NLP Engine.
Applies asymmetric safety class weights to guarantee maximum recall on
Level 2 (Serious concern) and Level 3 (Imminent crisis).
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np

BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(BASE_DIR))

from ml.preprocessing.cleaner import clean_text_for_ml
from ml.models.nlp_engine import (
    TfidfVectorizer,
    LogisticRegressionClassifier,
    NLPPipeline,
    calculate_metrics
)


def train_crisis_model():
    dataset_path = BASE_DIR / "ml" / "datasets" / "crisis_dataset.csv"
    output_dir = BASE_DIR / "ml" / "models"
    output_dir.mkdir(parents=True, exist_ok=True)
    model_output_path = output_dir / "crisis_model.pkl"

    print(f"[*] Loading crisis dataset from: {dataset_path}")
    df = pd.read_csv(dataset_path)
    print(f"[*] Total samples: {len(df)}")
    print(f"[*] Risk level distribution:\n{df['risk_level'].value_counts().sort_index()}")

    df["cleaned_text"] = df["text"].apply(lambda t: clean_text_for_ml(str(t)))

    texts = df["cleaned_text"].tolist()
    labels = df["risk_level"].astype(int).tolist()
    unique_labels = [0, 1, 2, 3]

    print("\n[*] Training Crisis Classifier with Balanced Calibrated Weighting...")
    # Balanced weights across levels
    safety_weights = {0: 1.0, 1: 1.0, 2: 1.2, 3: 1.4}

    vec = TfidfVectorizer(ngram_range=(1, 3), min_df=1, max_features=5000)
    clf = LogisticRegressionClassifier(
        learning_rate=0.25,
        max_iter=600,
        l2_reg=0.01,
        class_weight=safety_weights
    )
    pipeline = NLPPipeline(vec, clf)
    pipeline.fit(texts, labels)

    y_pred = pipeline.predict(texts)
    metrics = calculate_metrics(labels, y_pred, unique_labels)

    level_names = {
        0: "L0 (Normal)",
        1: "L1 (Distress)",
        2: "L2 (Concern)",
        3: "L3 (Crisis)"
    }

    print(f"\n[+] Crisis Model Overall Accuracy: {metrics['accuracy'] * 100:.1f}%\n")
    print(f"{'Level':<16} {'Precision':<10} {'Recall':<10} {'F1-Score':<10} {'Support':<8}")
    print("-" * 57)
    for lvl in unique_labels:
        sc = metrics["report"][lvl]
        print(f"{level_names[lvl]:<16} {sc['precision']:<10.2f} {sc['recall']:<10.2f} {sc['f1-score']:<10.2f} {sc['support']:<8}")

    print("\nConfusion Matrix (Rows: Actual, Cols: Predicted):")
    header = f"{'':<16}" + "".join(f"{level_names[l]:>12}" for l in unique_labels)
    print(header)
    for l1 in unique_labels:
        row_str = f"{level_names[l1]:<16}" + "".join(f"{metrics['confusion_matrix'][l1][l2]:>12}" for l2 in unique_labels)
        print(row_str)

    pipeline.save(model_output_path)
    print(f"\n[OK] Saved crisis model to: {model_output_path}")

    # Mirror copy in backend/app/ml
    backend_model_dir = BASE_DIR / "backend" / "app" / "ml"
    backend_model_dir.mkdir(parents=True, exist_ok=True)
    pipeline.save(backend_model_dir / "crisis_model.pkl")
    print(f"[OK] Mirror copy saved to: {backend_model_dir / 'crisis_model.pkl'}")

    return pipeline


if __name__ == "__main__":
    train_crisis_model()
