
import streamlit as st
from chatbot import HavenChatbot
from safety import safety_handler


# -----------------------------
# PAGE CONFIGURATION
# -----------------------------

st.set_page_config(
    page_title="Haven",
    page_icon="🫂",
    layout="centered"
)


# -----------------------------
# SESSION INITIALIZATION
# -----------------------------

if "haven" not in st.session_state:
    st.session_state.haven = HavenChatbot()

if "messages" not in st.session_state:
    st.session_state.messages = []

if "mode" not in st.session_state:
    st.session_state.mode = "Listen"


# -----------------------------
# HEADER
# -----------------------------

st.title("💙 Haven")

st.caption(
    "A supportive space to listen, reflect and explore."
)

st.info(
    "Haven is an AI prototype, not a replacement for "
    "professional mental health support."
)


# -----------------------------
# MODE SELECTION
# -----------------------------

st.subheader("Choose your conversation mode")

mode = st.radio(
    "How would you like Haven to respond?",
    ["Listen", "Reflect", "Suggest"],
    horizontal=True,
    key="mode"
)


# -----------------------------
# SIDEBAR
# -----------------------------

with st.sidebar:

    st.title("Haven")

    st.write("Your supportive conversation companion.")

    if st.button("Clear conversation", use_container_width=True):

        st.session_state.haven.clear_history()
        st.session_state.messages = []

        st.rerun()


# -----------------------------
# DISPLAY CHAT HISTORY
# -----------------------------

st.subheader("Your conversation")

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# -----------------------------
# USER INPUT
# -----------------------------

user_message = st.chat_input(
    "Share what's on your mind..."
)


# -----------------------------
# PROCESS MESSAGE
# -----------------------------

if user_message:

    # Check safety before normal chatbot processing
    safety_result = safety_handler.check_message(user_message)

    # Display user's message
    st.session_state.messages.append({
        "role": "user",
        "content": user_message
    })

    with st.chat_message("user"):
        st.markdown(user_message)

    # Handle safety concern independently
    if safety_result["requires_support"]:

        response = safety_result["message"]

    else:

        try:

            result = st.session_state.haven.send_message(
                message=user_message,
                mode=mode
            )

            response = result["response"]

        except Exception as error:

            st.error(f"Something went wrong: {error}")
            response = None

    # Display and save response
    if response:

        st.session_state.messages.append({
            "role": "assistant",
            "content": response
        })

        with st.chat_message("assistant"):
            st.markdown(response)


# -----------------------------
# FOOTER
# -----------------------------

st.divider()

st.caption(
    "Haven Prototype | AI-powered emotional support companion"
)
