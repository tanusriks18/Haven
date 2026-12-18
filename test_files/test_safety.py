
from app.safety import safety_handler

test_messages = [
    "I had a difficult day today.",
    "I am worried about my exams.",
    "I am in immediate danger."
]

for message in test_messages:

    result = safety_handler.check_message(message)

    print("\nUser:", message)
    print("Safety result:", result)
