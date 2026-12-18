
from prompts import get_mode_prompt
from llm_provider import llm_provider
from emotion_model import emotion_classifier

class HavenChatbot:

    def __init__(self):
        self.conversation_history = []

    def send_message(self, message, mode):

        message = message.strip()

        if not message:
            raise ValueError("Message cannot be empty.")

        # Step 1: Validate the selected mode
        system_prompt = get_mode_prompt(mode)

        # Step 2: Detect emotions
        emotions = emotion_classifier.predict(message)

        # Step 3: Get the existing conversation history
        history = self.conversation_history.copy()

        # Step 4: Generate the assistant response
        response = llm_provider.generate_response(
            message=message,
            mode=mode,
            history=history,
            emotions=emotions
        )

        # Step 5: Save the conversation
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
            "mode": mode
        }

    def get_history(self):
        return self.conversation_history

    def clear_history(self):
        self.conversation_history = []
