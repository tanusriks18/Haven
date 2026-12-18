
from prompts import get_mode_prompt
from llm_provider import llm_provider
from emotion_model import emotion_classifier
from safety import safety_handler


class HavenChatbot:

    def __init__(self):
        self.conversation_history = []

    def send_message(self, message, mode):

        message = message.strip()

        if not message:
            raise ValueError("Message cannot be empty.")

        # Validate mode and retrieve instructions
        system_prompt = get_mode_prompt(mode)

        # Check safety before normal processing
        safety_result = safety_handler.check_message(message)

        if safety_result["requires_support"]:
            response = safety_result["message"]

            emotions = []

        else:
            # Detect emotions
            emotions = emotion_classifier.predict(message)

            # Preserve previous conversation
            history = self.conversation_history.copy()

            # Generate response
            response = llm_provider.generate_response(
                message=message,
                mode=mode,
                history=history,
                system_prompt=system_prompt,
                emotions=emotions
            )

        # Save both messages in the same history
        self.conversation_history.append({
            "role": "user",
            "content": message
        })

        self.conversation_history.append({
            "role": "assistant",
            "content": response
        })

        return {
            "response": response,
            "emotions": emotions,
            "mode": mode,
            "safety_triggered": safety_result["requires_support"]
        }

    def get_history(self):
        return self.conversation_history

    def clear_history(self):
        self.conversation_history = []
