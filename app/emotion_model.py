import re
from pathlib import Path

import joblib

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "models" / "emotion_classifier.pkl"


class EmotionClassifier:
    """Lazy-loading wrapper around the trained GoEmotions classifier."""

    def __init__(self, model_path=MODEL_PATH):
        self.model_path = Path(model_path)
        self._loaded = False
        self.model = None
        self.vectorizer = None
        self.emotion_names = []
        self.threshold = 0.6

    def _ensure_loaded(self):
        if self._loaded:
            return

        if not self.model_path.exists():
            raise FileNotFoundError(
                f"Emotion model not found at {self.model_path}. "
                "Run notebooks/03_model_training.ipynb to generate it."
            )

        artifacts = joblib.load(self.model_path)
        self.model = artifacts["model"]
        self.vectorizer = artifacts["vectorizer"]
        self.emotion_names = artifacts["emotion_names"]
        self.threshold = artifacts["threshold"]
        self._loaded = True

    def predict(self, text):
        text = re.sub(r"\s+", " ", str(text)).strip()
        if not text:
            return []

        self._ensure_loaded()

        features = self.vectorizer.transform([text])
        probabilities = self.model.predict_proba(features)[0]

        predictions = []
        for index, probability in enumerate(probabilities):
            if probability >= self.threshold:
                predictions.append({
                    "emotion": self.emotion_names[index],
                    "confidence": round(float(probability), 4),
                })

        predictions.sort(key=lambda item: item["confidence"], reverse=True)
        return predictions


emotion_classifier = EmotionClassifier()
