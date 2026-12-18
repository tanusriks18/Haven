from app.llm_provider import GeminiLLMProvider, get_llm_provider, get_provider_status
from app.prompts import build_system_prompt

message = "I am worried about my future."
history = []
emotions = [
    {
        "emotion": "nervousness",
        "confidence": 0.92,
    }
]

provider = get_llm_provider()
print("Active provider status:", get_provider_status())

for mode in ["Listen", "Reflect", "Suggest"]:
    print("\n" + "=" * 40)
    print("MODE:", mode)
    print("=" * 40)

    system_prompt = build_system_prompt(mode=mode, emotions=emotions)
    response = provider.generate_response(
        message=message,
        mode=mode,
        history=history,
        system_prompt=system_prompt,
        emotions=emotions,
    )
    print(response)

# Verify Gemini history formatting without calling the live API.
dummy = object.__new__(GeminiLLMProvider)
from google.genai import types
dummy._types = types
contents = dummy._build_contents(
    history=[
        {"role": "assistant", "content": "Welcome!"},
        {"role": "user", "content": "I feel stressed about exams."},
        {"role": "assistant", "content": "That sounds heavy. Want to share more?"},
    ],
    message="Mostly my math paper tomorrow.",
)
assert [c.role for c in contents] == ["user", "model", "user"], (
    f"Unexpected Gemini turn order: {[c.role for c in contents]}"
)
print("\nGemini content formatting check passed:", [c.role for c in contents])
