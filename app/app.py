import os

import streamlit as st


def _sync_streamlit_secrets_to_env():
    """Expose Streamlit Cloud secrets as env vars before loading core modules."""
    try:
        for key in ("GEMINI_API_KEY", "GOOGLE_API_KEY", "GEMINI_MODEL", "LLM_PROVIDER"):
            if key in st.secrets and not os.getenv(key):
                os.environ[key] = str(st.secrets[key])
    except Exception:
        # No secrets.toml locally — core modules fall back to .env automatically.
        pass


_sync_streamlit_secrets_to_env()

try:
    from .chatbot import HavenChatbot
    from .llm_provider import get_llm_provider, get_provider_status
    from .prompts import MODE_DESCRIPTIONS, WELCOME_MESSAGE
except ImportError:
    from chatbot import HavenChatbot
    from llm_provider import get_llm_provider, get_provider_status
    from prompts import MODE_DESCRIPTIONS, WELCOME_MESSAGE


MODES = ["Listen", "Reflect", "Suggest"]

MODE_ICONS = {
    "Listen": "👂",
    "Reflect": "💭",
    "Suggest": "🌱",
}


# -----------------------------
# PAGE CONFIGURATION
# -----------------------------

st.set_page_config(
    page_title="Haven",
    page_icon="🩵",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# Subtle responsive tweaks for comfortable reading & tapping on phones
st.markdown(
    """
    <style>
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 5rem;
        max-width: 720px;
    }
    .stButton > button {
        border-radius: 14px;
        padding: 0.7rem 0.9rem;
        min-height: 3rem;
        font-weight: 500;
        text-align: left;
    }
    div[data-testid="stChatMessage"] {
        border-radius: 14px;
    }
    @media (max-width: 640px) {
        .block-container {
            padding-left: 0.9rem;
            padding-right: 0.9rem;
            padding-top: 1rem;
        }
        h1 {
            font-size: 1.85rem !important;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# -----------------------------
# SESSION INITIALIZATION
# -----------------------------

if "haven" not in st.session_state:
    st.session_state.haven = HavenChatbot()

if "selected_mode" not in st.session_state:
    st.session_state.selected_mode = "Listen"

if "mode_chosen" not in st.session_state:
    st.session_state.mode_chosen = False

if "show_emotions" not in st.session_state:
    st.session_state.show_emotions = True


# -----------------------------
# SIDEBAR
# -----------------------------

status = get_provider_status()

with st.sidebar:
    st.title("Haven")
    st.write("Your supportive conversation companion for college life.")

    st.divider()

    if status["is_live"]:
        st.success(f"AI: Live Gemini ({status['model']})")
    else:
        st.warning("AI: Mock mode (offline)")
        st.caption(
            "Copy `.env.example` to `.env` and add your `GEMINI_API_KEY` "
            "to turn on live responses."
        )

    if st.button("Refresh AI connection", use_container_width=True):
        st.session_state.haven.provider = get_llm_provider()
        st.rerun()

    st.divider()

    st.session_state.show_emotions = st.toggle(
        "Show emotion signals (prototype)",
        value=st.session_state.show_emotions,
    )

    if st.button("Clear conversation", use_container_width=True):
        st.session_state.haven.clear_history()
        st.session_state.mode_chosen = False
        st.session_state.selected_mode = "Listen"
        st.rerun()

    st.divider()
    st.caption(
        "Haven is an AI prototype, not a replacement for professional "
        "mental-health support. Emotion labels are rough contextual signals, "
        "not clinical assessments."
    )


# -----------------------------
# HEADER
# -----------------------------

st.title("🩵 Haven")
st.caption(
    "A supportive space for students to listen, reflect, and explore next steps. "
    "Prototype — not a substitute for professional care."
)


# -----------------------------
# WELCOME & MODE SELECTION
# -----------------------------

history = st.session_state.haven.get_history()

with st.chat_message("assistant"):
    st.markdown(WELCOME_MESSAGE)

if not st.session_state.mode_chosen and not history:
    cols = st.columns(3)
    for col, mode_option in zip(cols, MODES):
        with col:
            label = f"{MODE_ICONS[mode_option]} {mode_option}"
            if st.button(
                label,
                help=MODE_DESCRIPTIONS[mode_option],
                use_container_width=True,
                key=f"pick_{mode_option}",
            ):
                st.session_state.selected_mode = mode_option
                st.session_state.mode_chosen = True
                st.rerun()
            st.caption(MODE_DESCRIPTIONS[mode_option])
else:
    chosen = st.radio(
        "Current mode (switch anytime — conversation stays continuous)",
        MODES,
        index=MODES.index(st.session_state.selected_mode),
        horizontal=True,
        format_func=lambda m: f"{MODE_ICONS[m]} {m}",
    )
    st.session_state.selected_mode = chosen
    st.session_state.mode_chosen = True

    if not history:
        with st.chat_message("assistant"):
            st.markdown(
                f"Got it — we're in **{chosen}** mode "
                f"({MODE_DESCRIPTIONS[chosen].lower()}). "
                "Whenever you're ready, share what's on your mind."
            )


# -----------------------------
# CONVERSATION HISTORY
# -----------------------------

for message in history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if (
            message["role"] == "assistant"
            and st.session_state.show_emotions
            and message.get("emotions")
            and not message.get("safety_triggered")
        ):
            with st.expander("Emotion signals (prototype)"):
                for item in message["emotions"]:
                    st.write(
                        f"**{item['emotion']}**: {item['confidence']:.0%}"
                    )


# -----------------------------
# USER INPUT
# -----------------------------

user_message = st.chat_input("Share what's on your mind...")

if user_message:
    st.session_state.mode_chosen = True

    try:
        with st.spinner("Thinking..."):
            st.session_state.haven.send_message(
                message=user_message,
                mode=st.session_state.selected_mode,
            )
        st.rerun()
    except Exception as error:
        st.error(f"Something went wrong: {error}")


# -----------------------------
# FOOTER
# -----------------------------

mode_badge = "Live Gemini" if status["is_live"] else "Offline mock mode"
st.caption(f"Haven Prototype · {mode_badge}")
