
from app.llm_provider import llm_provider

message = "I am worried about my future."

history = []

emotions = [
    {
        "emotion": "nervousness",
        "confidence": 0.92
    }
]

for mode in ["Listen", "Reflect", "Suggest"]:

    print("\n" + "=" * 40)
    print("MODE:", mode)
    print("=" * 40)

    response = llm_provider.generate_response(
        message=message,
        mode=mode,
        history=history,
        emotions=emotions
    )

    print(response)
