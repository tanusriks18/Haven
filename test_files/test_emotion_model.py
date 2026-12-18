
from app.emotion_model import emotion_classifier

message = "I am worried about my future."

results = emotion_classifier.predict(message)

print("Input:", message)
print("Emotion predictions:")

for result in results:
    print(
        result["emotion"],
        "->",
        result["confidence"]
    )
