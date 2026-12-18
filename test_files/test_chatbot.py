
from app.chatbot import HavenChatbot

# Create chatbot
haven = HavenChatbot()

# First message
result1 = haven.send_message(
    "I am worried about my future.",
    "Listen"
)

print("\nFIRST RESPONSE:")
print(result1)

# Second message
result2 = haven.send_message(
    "I am also worried about my examinations.",
    "Reflect"
)

print("\nSECOND RESPONSE:")
print(result2)

# Display conversation history
print("\nCONVERSATION HISTORY:")
for message in haven.get_history():
    print(message["role"], ":", message["content"])

# Display total messages
print("\nTotal messages:", len(haven.get_history()))
