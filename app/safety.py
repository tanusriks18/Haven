
class SafetyHandler:

    def check_message(self, message):

        text = message.lower().strip()

        # Basic rule-based safety screening.
        # This is only a prototype, not a reliable risk detector.

        concern_phrases = [
            "i am not safe",
            "someone is hurting me",
            "i am in immediate danger",
            "i might hurt someone",
            "i need urgent help"
        ]

        for phrase in concern_phrases:
            if phrase in text:
                return {
                    "requires_support": True,
                    "message": (
                        "Your safety matters. If you are in immediate "
                        "danger, contact local emergency services or "
                        "a trusted person who can help you right now. "
                        "You do not have to handle this alone."
                    )
                }

        return {
            "requires_support": False,
            "message": None
        }


safety_handler = SafetyHandler()
