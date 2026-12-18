
import re


class SafetyHandler:

    # Basic rule-based safety screening.
    # This is only a prototype, NOT a clinically validated risk detector.
    CONCERN_PATTERNS = [
        r"\bi('?m| am) not safe\b",
        r"\bsomeone is hurting me\b",
        r"\bi('?m| am) in immediate danger\b",
        r"\bi might hurt someone\b",
        r"\bi need urgent help\b",
        r"\bwant to (die|end (it|my life)|kill myself|hurt myself)\b",
        r"\b(kill|hurt|harm) myself\b",
        r"\bsuicid(e|al)\b",
        r"\bno reason to live\b",
        r"\bself[- ]harm\b",
    ]

    SUPPORT_MESSAGE = (
        "Your safety matters, and you don't have to carry this alone. "
        "Please consider reaching out to someone who can help right now:\n\n"
        "- **Immediate danger:** Contact your local emergency services.\n"
        "- **Someone nearby:** Talk to a trusted friend, family member, or your campus counselling centre.\n"
        "- **Crisis helpline:** Find free, confidential support in your country at https://findahelpline.com/"
    )

    def check_message(self, message):

        text = re.sub(r"\s+", " ", str(message).lower()).strip()

        for pattern in self.CONCERN_PATTERNS:
            if re.search(pattern, text):
                return {
                    "requires_support": True,
                    "message": self.SUPPORT_MESSAGE,
                }

        return {
            "requires_support": False,
            "message": None,
        }


safety_handler = SafetyHandler()
