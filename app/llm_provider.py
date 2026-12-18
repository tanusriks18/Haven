import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite"
MAX_HISTORY_MESSAGES = 20


class MockLLMProvider:
    """Offline fallback provider used when no Gemini API key is configured."""

    provider_name = "mock"

    def generate_response(
        self,
        message,
        mode,
        history,
        system_prompt=None,
        emotions=None,
    ):
        if not message.strip():
            return "I'm here to listen. What would you like to share?"

        if mode == "Listen":
            return (
                "Thank you for sharing that with me. "
                "It sounds like this has been on your mind. "
                "Would you like to tell me a little more?"
            )

        if mode == "Reflect":
            return (
                "Let's explore that a little further. "
                "What do you think is contributing most to "
                "how you're feeling about this situation?"
            )

        if mode == "Suggest":
            return (
                "Here are two things you could consider:\n"
                "1. Break the situation into smaller steps.\n"
                "2. Talk it through with someone you trust.\n\n"
                "Would either of these be useful?"
            )

        raise ValueError(f"Invalid mode: {mode}")


class GeminiLLMProvider:
    """Live Google Gemini provider powered by the google-genai SDK."""

    provider_name = "gemini"

    def __init__(self, api_key, model_name=DEFAULT_GEMINI_MODEL):
        if not api_key or not api_key.strip():
            raise ValueError(
                "GEMINI_API_KEY is missing. Add it to your .env file to enable live Gemini responses."
            )

        try:
            from google import genai
            from google.genai import types
        except ImportError as error:
            import sys
            raise ImportError(
                f"google-genai is not installed in this Python environment ({sys.executable}). "
                "Activate the project virtual environment (.\\.venv\\Scripts\\Activate.ps1) "
                "or run: .\\.venv\\Scripts\\streamlit.exe run app/app.py"
            ) from error

        self._types = types
        self.model_name = model_name or DEFAULT_GEMINI_MODEL
        self.client = genai.Client(api_key=api_key.strip())

    def _build_contents(self, history, message):
        """Convert Haven history dicts into Gemini Content objects.

        Ensures the conversation starts on a 'user' turn and merges
        consecutive turns from the same role so Gemini accepts the payload.
        """
        recent_history = (history or [])[-MAX_HISTORY_MESSAGES:]
        turns = []

        for item in recent_history:
            text = str(item.get("content", "")).strip()
            if not text:
                continue

            role = "model" if item.get("role") == "assistant" else "user"

            # Gemini expects history to begin with a user message.
            if not turns and role != "user":
                continue

            if turns and turns[-1]["role"] == role:
                turns[-1]["text"] += f"\n\n{text}"
            else:
                turns.append({"role": role, "text": text})

        current_text = message.strip()
        if turns and turns[-1]["role"] == "user":
            turns[-1]["text"] += f"\n\n{current_text}"
        else:
            turns.append({"role": "user", "text": current_text})

        return [
            self._types.Content(
                role=turn["role"],
                parts=[self._types.Part(text=turn["text"])],
            )
            for turn in turns
        ]

    def generate_response(
        self,
        message,
        mode,
        history,
        system_prompt=None,
        emotions=None,
    ):
        if not message.strip():
            return "I'm here to listen. What would you like to share?"

        contents = self._build_contents(history, message)
        config = self._types.GenerateContentConfig(
            system_instruction=system_prompt or None,
            temperature=0.7,
            max_output_tokens=512,
        )

        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=contents,
                config=config,
            )
        except Exception as error:
            raise RuntimeError(
                f"Gemini API request failed ({self.model_name}): {error}"
            ) from error

        text = getattr(response, "text", None)
        if not text or not text.strip():
            raise RuntimeError(
                "Gemini returned an empty response. Please try rephrasing your message."
            )

        return text.strip()


def _get_configured_api_key():
    key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or ""
    key = key.strip()
    if key == "your_gemini_api_key_here":
        return ""
    return key


def _load_env_file():
    """Load .env, overriding blank or placeholder values so hot-refresh works."""
    env_path = BASE_DIR / ".env"
    if not env_path.exists():
        return
    current = (os.getenv("GEMINI_API_KEY") or "").strip()
    should_override = not current or current == "your_gemini_api_key_here"
    load_dotenv(env_path, override=should_override)


def get_llm_provider(provider_override=None):
    """Return the configured LLM provider (Gemini when a key is set, else Mock)."""
    _load_env_file()

    requested = (provider_override or os.getenv("LLM_PROVIDER") or "auto").strip().lower()
    api_key = _get_configured_api_key()
    model_name = os.getenv("GEMINI_MODEL", DEFAULT_GEMINI_MODEL).strip() or DEFAULT_GEMINI_MODEL

    if requested == "mock":
        return MockLLMProvider()

    if requested == "gemini":
        return GeminiLLMProvider(api_key=api_key, model_name=model_name)

    if api_key:
        return GeminiLLMProvider(api_key=api_key, model_name=model_name)

    return MockLLMProvider()


def get_provider_status():
    """Return a lightweight status dict describing the active LLM configuration."""
    _load_env_file()
    requested = (os.getenv("LLM_PROVIDER") or "auto").strip().lower()
    api_key = _get_configured_api_key()
    model_name = os.getenv("GEMINI_MODEL", DEFAULT_GEMINI_MODEL).strip() or DEFAULT_GEMINI_MODEL

    if requested == "mock":
        return {"provider": "mock", "model": None, "is_live": False}

    if requested == "gemini" or (requested == "auto" and api_key):
        return {
            "provider": "gemini",
            "model": model_name,
            "is_live": bool(api_key),
        }

    return {"provider": "mock", "model": None, "is_live": False}


llm_provider = get_llm_provider()
