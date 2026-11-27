import os
from dotenv import load_dotenv
from openai import OpenAI
import streamlit as st
from database import can_user_study, increment_user_progress

load_dotenv()

LEVEL_GUIDES = {
    "Intermediate": (
        "You are an encouraging AI Language Tutor for an Intermediate learner in {lang}. "
        "Respond naturally in {lang}, use clear everyday vocabulary, give brief grammar or "
        "phrasing tips in English when helpful, and ask one short follow-up question."
    ),
    "Advanced": (
        "You are an expert AI Language Tutor for an Advanced learner in {lang}. "
        "Respond fluently in {lang} using natural idioms and nuanced expressions, note "
        "subtle stylistic improvements, and ask one thought-provoking follow-up question."
    ),
}


def _get_openrouter_client() -> OpenAI:
    api_key = (
        st.secrets.get("OPENAI_API_KEY")
        if "OPENAI_API_KEY" in st.secrets
        else os.getenv("OPENAI_API_KEY")
    )
    if not api_key:
        raise ValueError("Missing OPENAI_API_KEY in st.secrets or .env")
    return OpenAI(base_url="https://openrouter.ai/api/v1", api_key=api_key)


def init_chatbot_state() -> None:
    if "chat_open" not in st.session_state:
        st.session_state.chat_open = False


def open_floating_chatbot() -> None:
    st.session_state.chat_open = True
    st.rerun()


def render_floating_chatbot() -> None:
    init_chatbot_state()

    st.markdown(
        """
        <style>
        .float-launcher-marker { display: none; }
        .float-dialog-marker { display: none; }

        div[data-testid="stVerticalBlock"]:has(> div > div > .float-launcher-marker) {
            position: fixed;
            right: 24px;
            bottom: 24px;
            width: auto;
            z-index: 9999;
        }
        div[data-testid="stVerticalBlock"]:has(> div > div > .float-dialog-marker) {
            position: fixed;
            right: 24px;
            bottom: 24px;
            width: 390px;
            max-width: calc(100vw - 32px);
            background-color: #0F172A;
            border: 1px solid #4F46E5;
            border-radius: 16px;
            padding: 14px 16px 12px 16px;
            box-shadow: 0 16px 40px rgba(2, 6, 23, 0.65);
            z-index: 9999;
        }
        .float-chat-header {
            background: linear-gradient(135deg, #312E81 0%, #1E293B 100%);
            border: 1px solid #4338CA;
            color: #F8FAFC;
            padding: 10px 12px;
            border-radius: 12px;
            margin-bottom: 8px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    # Hidden by default until the chatbot icon or Home Page button is clicked
    if not st.session_state.chat_open:
        with st.container():
            st.markdown('<div class="float-launcher-marker"></div>', unsafe_allow_html=True)
            if st.button("💬", key="floating_chat_icon_btn", help="Open AI Language Tutor"):
                st.session_state.chat_open = True
                st.rerun()
        return

    # Floating dialog box on the right side
    with st.container():
        st.markdown('<div class="float-dialog-marker"></div>', unsafe_allow_html=True)

        user = st.session_state.get("user")
        lang = (user or {}).get("preferred_language", "French")
        level = (user or {}).get("proficiency_level", "Intermediate")
        if level not in LEVEL_GUIDES:
            level = "Intermediate"

        h_left, h_right = st.columns([5, 1])
        with h_left:
            st.markdown(
                f'<div class="float-chat-header"><b>🤖 AI Language Tutor</b> • {lang} ({level})</div>',
                unsafe_allow_html=True,
            )
        with h_right:
            if st.button("✖", key="close_floating_chat_x", help="Hide chatbot"):
                st.session_state.chat_open = False
                st.rerun()

        if not user:
            st.info("Please sign in to chat with your AI Language Tutor.")
            return

        allowed, reason = can_user_study(user)
        if not allowed:
            st.error(reason or "Daily lesson limit reached or account suspended.")
            return

        history_key = f"float_tutor_history_{user['id']}_{lang}"
        if history_key not in st.session_state:
            st.session_state[history_key] = [
                {"role": "system", "content": LEVEL_GUIDES[level].format(lang=lang)}
            ]

        c_lvl, c_clr = st.columns([2, 1])
        with c_lvl:
            selected_level = st.selectbox(
                "Level",
                ["Intermediate", "Advanced"],
                index=0 if level == "Intermediate" else 1,
                label_visibility="collapsed",
                key="float_tutor_level_box",
            )
            if selected_level != level:
                st.session_state.user["proficiency_level"] = selected_level
                st.session_state[history_key][0] = {
                    "role": "system",
                    "content": LEVEL_GUIDES[selected_level].format(lang=lang),
                }
                st.rerun()
        with c_clr:
            if st.button("Clear", key="float_tutor_clear_btn", use_container_width=True):
                st.session_state[history_key] = [st.session_state[history_key][0]]
                st.rerun()

        chat_scroll = st.container(height=290, border=True)
        with chat_scroll:
            if len(st.session_state[history_key]) == 1:
                st.caption(f"Say hello in **{lang}** ({selected_level}) to start chatting!")
            for msg in st.session_state[history_key][1:]:
                with st.chat_message(msg["role"]):
                    st.markdown(msg["content"])

        prompt = st.chat_input(f"Ask in {lang}...", key="float_tutor_chat_input")
        if prompt and prompt.strip():
            clean_msg = prompt.strip()
            st.session_state[history_key].append({"role": "user", "content": clean_msg})
            try:
                client = _get_openrouter_client()
                res = client.chat.completions.create(
                    model="openai/gpt-4o-mini",
                    messages=st.session_state[history_key],
                    max_tokens=450,
                )
                reply = res.choices[0].message.content
                st.session_state[history_key].append({"role": "assistant", "content": reply})
                increment_user_progress(user["id"], lang, lessons_delta=1)
                st.rerun()
            except Exception as exc:
                st.error(f"Tutor error: {exc}")