try:
    from .prompts import build_system_prompt, get_mode_prompt
    from .llm_provider import get_llm_provider
    from .emotion_model import emotion_classifier
    from .safety import safety_handler
except ImportError:
    from prompts import build_system_prompt, get_mode_prompt
    from llm_provider import get_llm_provider
    from emotion_model import emotion_classifier
    from safety import safety_handler


class HavenChatbot:
    """UI-agnostic conversation engine shared by Streamlit and future mobile APIs."""

    def __init__(self, provider=None, classifier=None, safety=None):
        self.conversation_history = []
        self.provider = provider if provider is not None else get_llm_provider()
        self.classifier = classifier if classifier is not None else emotion_classifier
        self.safety = safety if safety is not None else safety_handler

    def send_message(self, message, mode):
        message = str(message).strip()

        if not message:
            raise ValueError("Message cannot be empty.")

        # Validate mode early before running classifier or LLM calls.
        get_mode_prompt(mode)

        # Check safety before normal processing.
        safety_result = self.safety.check_message(message)

        if safety_result["requires_support"]:
            response = safety_result["message"]
            emotions = []
        else:
            # Detect emotions as a soft contextual signal.
            try:
                emotions = self.classifier.predict(message)
            except FileNotFoundError:
                emotions = []

            system_prompt = build_system_prompt(mode=mode, emotions=emotions)

            # Pass only role/content pairs from previous turns.
            history = [
                {"role": item["role"], "content": item["content"]}
                for item in self.conversation_history
            ]

            response = self.provider.generate_response(
                message=message,
                mode=mode,
                history=history,
                system_prompt=system_prompt,
                emotions=emotions,
            )

        self.conversation_history.append({
            "role": "user",
            "content": message,
            "mode": mode,
        })

        self.conversation_history.append({
            "role": "assistant",
            "content": response,
            "mode": mode,
            "emotions": emotions,
            "safety_triggered": safety_result["requires_support"],
        })

        return {
            "response": response,
            "emotions": emotions,
            "mode": mode,
            "safety_triggered": safety_result["requires_support"],
            "provider": getattr(self.provider, "provider_name", "unknown"),
        }

    def get_history(self):
        return self.conversation_history

    def clear_history(self):
        self.conversation_history = []
