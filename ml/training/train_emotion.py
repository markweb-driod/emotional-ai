"""Training script for Emotion Classifier using pure NumPy NLP Engine.
Evaluates accuracy, F1 score, and confusion matrix, then serializes model.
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


def train_emotion_model():
    dataset_path = BASE_DIR / "ml" / "datasets" / "emotion_dataset.csv"
    output_dir = BASE_DIR / "ml" / "models"
    output_dir.mkdir(parents=True, exist_ok=True)
    model_output_path = output_dir / "emotion_model.pkl"

    print(f"[*] Loading emotion dataset from: {dataset_path}")
    df = pd.read_csv(dataset_path)
    print(f"[*] Total samples: {len(df)}")
    print(f"[*] Class distribution:\n{df['emotion'].value_counts()}")

    df["cleaned_text"] = df["text"].apply(lambda t: clean_text_for_ml(str(t)))

    texts = df["cleaned_text"].tolist()
    labels = df["emotion"].tolist()
    unique_labels = sorted(list(set(labels)))

    print("\n[*] Training Emotion TF-IDF + Logistic Regression Model...")
    vec = TfidfVectorizer(ngram_range=(1, 2), min_df=1, max_features=4000)
    clf = LogisticRegressionClassifier(learning_rate=0.25, max_iter=600, l2_reg=0.005)
    pipeline = NLPPipeline(vec, clf)
    pipeline.fit(texts, labels)

    # In-sample evaluation
    y_pred = pipeline.predict(texts)
    metrics = calculate_metrics(labels, y_pred, unique_labels)

    print(f"\n[+] Model Accuracy: {metrics['accuracy'] * 100:.1f}%\n")
    print(f"{'Emotion':<14} {'Precision':<10} {'Recall':<10} {'F1-Score':<10} {'Support':<8}")
    print("-" * 55)
    for emo, sc in metrics["report"].items():
        print(f"{emo:<14} {sc['precision']:<10.2f} {sc['recall']:<10.2f} {sc['f1-score']:<10.2f} {sc['support']:<8}")

    print("\nConfusion Matrix (Rows: Actual, Cols: Predicted):")
    header = f"{'':<12}" + "".join(f"{l[:4]:>6}" for l in unique_labels)
    print(header)
    for l1 in unique_labels:
        row_str = f"{l1:<12}" + "".join(f"{metrics['confusion_matrix'][l1][l2]:>6}" for l2 in unique_labels)
        print(row_str)

    # Save models
    pipeline.save(model_output_path)
    print(f"\n[OK] Saved emotion model to: {model_output_path}")

    # Mirror copy in backend/app/ml
    backend_model_dir = BASE_DIR / "backend" / "app" / "ml"
    backend_model_dir.mkdir(parents=True, exist_ok=True)
    pipeline.save(backend_model_dir / "emotion_model.pkl")
    print(f"[OK] Mirror copy saved to: {backend_model_dir / 'emotion_model.pkl'}")

    return pipeline


if __name__ == "__main__":
    train_emotion_model()
