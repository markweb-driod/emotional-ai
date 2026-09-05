"""Pure NumPy NLP Classification Engine.
Implements TF-IDF feature extraction (unigrams & bigrams) and Multinomial
Logistic Regression with Softmax, L2 regularization, and custom class-weights.
Guarantees 100% portability and compliance without external binary C dependencies.
"""

import math
import re
import pickle
from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional
import numpy as np


ENGLISH_STOP_WORDS = {
    "a", "about", "above", "after", "again", "against", "all", "am", "an", "and",
    "any", "are", "as", "at", "be", "because", "been", "before", "being", "below",
    "between", "both", "but", "by", "could", "did", "do", "does", "doing", "down",
    "during", "each", "few", "for", "from", "further", "had", "has", "have", "having",
    "he", "her", "here", "hers", "herself", "him", "himself", "his", "how", "i", "if",
    "in", "into", "is", "it", "its", "itself", "me", "more", "most", "my", "myself",
    "nor", "of", "on", "once", "only", "or", "other", "our", "ours", "ourselves", "out",
    "over", "own", "same", "she", "should", "so", "some", "such", "than", "that", "the",
    "their", "theirs", "them", "themselves", "then", "there", "these", "they", "this",
    "those", "through", "to", "too", "under", "until", "up", "very", "was", "we", "were",
    "what", "when", "where", "which", "while", "who", "whom", "why", "with", "you", "your",
    "yours", "yourself", "yourselves"
}


class TfidfVectorizer:
    def __init__(self, ngram_range: Tuple[int, int] = (1, 2), min_df: int = 1, max_features: int = 5000, remove_stop_words: bool = True):
        self.ngram_range = ngram_range
        self.min_df = min_df
        self.max_features = max_features
        self.remove_stop_words = remove_stop_words
        self.vocabulary_: Dict[str, int] = {}
        self.idf_: np.ndarray = np.array([])
        self.num_docs_: int = 0

    def _tokenize(self, text: str) -> List[str]:
        words = re.findall(r"\b[a-zA-Z0-9']+\b", text.lower())
        if self.remove_stop_words:
            filtered_words = [w for w in words if w not in ENGLISH_STOP_WORDS and len(w) > 1]
            if not filtered_words:
                filtered_words = words
        else:
            filtered_words = words

        tokens: List[str] = []
        n_words = len(filtered_words)
        min_n, max_n = self.ngram_range
        for n in range(min_n, max_n + 1):
            for i in range(n_words - n + 1):
                tokens.append(" ".join(filtered_words[i:i + n]))
        return tokens

    def fit(self, raw_documents: List[str]) -> "TfidfVectorizer":
        doc_freq: Dict[str, int] = {}
        self.num_docs_ = len(raw_documents)

        for doc in raw_documents:
            tokens = set(self._tokenize(doc))
            for token in tokens:
                doc_freq[token] = doc_freq.get(token, 0) + 1

        # Filter by min_df and sort by frequency
        filtered_terms = [
            (term, freq) for term, freq in doc_freq.items() if freq >= self.min_df
        ]
        filtered_terms.sort(key=lambda x: x[1], reverse=True)
        if self.max_features and len(filtered_terms) > self.max_features:
            filtered_terms = filtered_terms[:self.max_features]

        self.vocabulary_ = {term: idx for idx, (term, _) in enumerate(filtered_terms)}
        
        # Smooth IDF: log((1 + N) / (1 + df)) + 1.0
        n_features = len(self.vocabulary_)
        idf = np.zeros(n_features, dtype=np.float64)
        for term, idx in self.vocabulary_.items():
            df = doc_freq.get(term, 1)
            idf[idx] = math.log((1.0 + self.num_docs_) / (1.0 + df)) + 1.0
        self.idf_ = idf
        return self

    def transform(self, raw_documents: List[str]) -> np.ndarray:
        n_docs = len(raw_documents)
        n_features = len(self.vocabulary_)
        X = np.zeros((n_docs, n_features), dtype=np.float64)

        for doc_idx, doc in enumerate(raw_documents):
            tokens = self._tokenize(doc)
            for token in tokens:
                if token in self.vocabulary_:
                    feature_idx = self.vocabulary_[token]
                    X[doc_idx, feature_idx] += 1.0

        # Sublinear TF scaling: 1 + log(tf) if tf > 0
        mask = X > 0
        X[mask] = 1.0 + np.log(X[mask])

        # Multiply by IDF
        X = X * self.idf_

        # L2 Normalization per document row
        norms = np.linalg.norm(X, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        X = X / norms
        return X

    def fit_transform(self, raw_documents: List[str]) -> np.ndarray:
        self.fit(raw_documents)
        return self.transform(raw_documents)


class LogisticRegressionClassifier:
    def __init__(
        self,
        learning_rate: float = 0.1,
        max_iter: int = 500,
        l2_reg: float = 0.01,
        class_weight: Optional[Dict[Any, float]] = None,
        random_state: int = 42
    ):
        self.learning_rate = learning_rate
        self.max_iter = max_iter
        self.l2_reg = l2_reg
        self.class_weight = class_weight or {}
        self.random_state = random_state
        self.classes_: List[Any] = []
        self.weights_: np.ndarray = np.array([])
        self.bias_: np.ndarray = np.array([])

    def _softmax(self, z: np.ndarray) -> np.ndarray:
        exp_z = np.exp(z - np.max(z, axis=1, keepdims=True))
        return exp_z / np.sum(exp_z, axis=1, keepdims=True)

    def fit(self, X: np.ndarray, y: List[Any]) -> "LogisticRegressionClassifier":
        np.random.seed(self.random_state)
        self.classes_ = sorted(list(set(y)))
        n_classes = len(self.classes_)
        n_samples, n_features = X.shape

        class_to_idx = {c: i for i, c in enumerate(self.classes_)}
        y_indices = np.array([class_to_idx[val] for val in y])

        # One-hot encoding
        Y_one_hot = np.zeros((n_samples, n_classes), dtype=np.float64)
        Y_one_hot[np.arange(n_samples), y_indices] = 1.0

        # Sample weights from class_weight
        sample_weights = np.ones(n_samples, dtype=np.float64)
        if self.class_weight:
            for i, val in enumerate(y):
                sample_weights[i] = self.class_weight.get(val, 1.0)
            # Normalize sample weights
            sample_weights = sample_weights / np.mean(sample_weights)

        # Initialize weights and bias with small values
        self.weights_ = np.random.randn(n_features, n_classes) * 0.01
        self.bias_ = np.zeros((1, n_classes), dtype=np.float64)

        # Gradient Descent with Momentum
        v_w = np.zeros_like(self.weights_)
        v_b = np.zeros_like(self.bias_)
        momentum = 0.9

        for _ in range(self.max_iter):
            # Forward pass: Z = XW + b
            logits = np.dot(X, self.weights_) + self.bias_
            probs = self._softmax(logits)

            # Error gradient weighted by sample importance
            error = (probs - Y_one_hot) * sample_weights[:, np.newaxis]

            # Gradients with L2 regularization
            grad_w = (np.dot(X.T, error) / n_samples) + (self.l2_reg * self.weights_)
            grad_b = (np.sum(error, axis=0, keepdims=True) / n_samples) + (self.l2_reg * self.bias_)

            # Momentum update
            v_w = momentum * v_w + self.learning_rate * grad_w
            v_b = momentum * v_b + self.learning_rate * grad_b

            self.weights_ -= v_w
            self.bias_ -= v_b

        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        logits = np.dot(X, self.weights_) + self.bias_
        return self._softmax(logits)

    def predict(self, X: np.ndarray) -> List[Any]:
        probs = self.predict_proba(X)
        pred_indices = np.argmax(probs, axis=1)
        return [self.classes_[idx] for idx in pred_indices]


class NLPPipeline:
    def __init__(self, vectorizer: TfidfVectorizer, classifier: LogisticRegressionClassifier):
        self.vectorizer = vectorizer
        self.classifier = classifier
        self.classes_ = []

    def fit(self, texts: List[str], labels: List[Any]) -> "NLPPipeline":
        X = self.vectorizer.fit_transform(texts)
        self.classifier.fit(X, labels)
        self.classes_ = self.classifier.classes_
        return self

    def predict(self, texts: List[str]) -> List[Any]:
        probs = self.predict_proba(texts)
        pred_indices = np.argmax(probs, axis=1)
        return [self.classes_[idx] for idx in pred_indices]

    def predict_proba(self, texts: List[str]) -> np.ndarray:
        X = self.vectorizer.transform(texts)
        probs = self.classifier.predict_proba(X)
        
        # OOV handling: If text matches 0 features in vocabulary, default to neutral/baseline
        zero_mask = (np.sum(np.abs(X), axis=1) == 0)
        if np.any(zero_mask):
            zero_rows = np.where(zero_mask)[0]
            if 0 in self.classes_:
                zero_idx = self.classes_.index(0)
                for r in zero_rows:
                    probs[r, :] = 0.05 / max(len(self.classes_) - 1, 1)
                    probs[r, zero_idx] = 0.95
            elif "neutral" in self.classes_:
                neut_idx = self.classes_.index("neutral")
                for r in zero_rows:
                    probs[r, :] = 0.05 / max(len(self.classes_) - 1, 1)
                    probs[r, neut_idx] = 0.95
        return probs

    def save(self, filepath: Path):
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, "wb") as f:
            pickle.dump(self, f)

    @classmethod
    def load(cls, filepath: Path) -> "NLPPipeline":
        with open(filepath, "rb") as f:
            return pickle.load(f)


def calculate_metrics(y_true: List[Any], y_pred: List[Any], labels: List[Any]) -> Dict[str, Any]:
    """Calculates accuracy, per-class precision, recall, and F1."""
    n = len(y_true)
    acc = sum(1 for yt, yp in zip(y_true, y_pred) if yt == yp) / n if n > 0 else 0.0

    report = {}
    for label in labels:
        tp = sum(1 for yt, yp in zip(y_true, y_pred) if yt == label and yp == label)
        fp = sum(1 for yt, yp in zip(y_true, y_pred) if yt != label and yp == label)
        fn = sum(1 for yt, yp in zip(y_true, y_pred) if yt == label and yp != label)

        precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (2 * precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0

        report[label] = {
            "precision": round(precision, 3),
            "recall": round(recall, 3),
            "f1-score": round(f1, 3),
            "support": sum(1 for yt in y_true if yt == label)
        }

    # Confusion matrix
    cm = {l1: {l2: 0 for l2 in labels} for l1 in labels}
    for yt, yp in zip(y_true, y_pred):
        if yt in cm and yp in cm[yt]:
            cm[yt][yp] += 1

    return {
        "accuracy": round(acc, 3),
        "report": report,
        "confusion_matrix": cm
    }
