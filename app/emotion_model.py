
import joblib
import re
from pathlib import Path


# Locate the project directory
BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = BASE_DIR / "models" / "emotion_classifier.pkl"


class EmotionClassifier:

    def __init__(self):

        artifacts = joblib.load(MODEL_PATH)

        self.model = artifacts["model"]
        self.vectorizer = artifacts["vectorizer"]
        self.emotion_names = artifacts["emotion_names"]
        self.threshold = artifacts["threshold"]

    def predict(self, text):

        text = re.sub(r"\s+", " ", str(text)).strip()

        if not text:
            return []

        features = self.vectorizer.transform([text])

        probabilities = self.model.predict_proba(features)[0]

        predictions = []

        for index, probability in enumerate(probabilities):

            if probability >= self.threshold:

                predictions.append({
                    "emotion": self.emotion_names[index],
                    "confidence": round(float(probability), 4)
                })

        predictions.sort(
            key=lambda item: item["confidence"],
            reverse=True
        )

        return predictions


# Create classifier instance
emotion_classifier = EmotionClassifier()
