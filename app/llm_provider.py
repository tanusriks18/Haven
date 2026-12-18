
class MockLLMProvider:

    def generate_response(self, message, mode, history, emotions=None):

        message = message.strip()

        if not message:
            return "I'm here to listen. What would you like to share?"

        if mode == "Listen":
            return (
                "Thank you for sharing that with me. "
                "It sounds like this has been on your mind. "
                "Would you like to tell me a little more?"
            )

        elif mode == "Reflect":
            return (
                "Let's explore that a little further. "
                "What do you think is contributing most to how "
                "you're feeling about this situation?"
            )

        elif mode == "Suggest":
            return (
                "Here are two things you could consider:\n"
                "1. Break the situation into smaller, manageable steps.\n"
                "2. Talk it through with someone you trust.\n\n"
                "Would either of these be useful?"
            )

        else:
            raise ValueError(f"Invalid mode: {mode}")


# Create one provider instance
llm_provider = MockLLMProvider()
