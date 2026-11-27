"""Floating chatbot: a round 💬 button fixed at the bottom-right that opens a chat dialog.

Closed by default. Uses OpenRouter (OPENROUTER_API_KEY / OPENROUTER_MODEL from .env).
Usage in app.py:
    from chatbot_widget import render_floating_chatbot
    ...
    render_floating_chatbot()   # call once, at the end of main()
"""
import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

ENV_PATH = Path(__file__).resolve().parent / ".env"   # .env next to this file / app.py
load_dotenv(ENV_PATH, override=True)                   # override=True beats an empty system variable
KEY_NAMES = ("OPENROUTER_API_KEY", "OPENROUTER_KEY", "OPEN_ROUTER_API_KEY", "OPENAI_API_KEY")

BASE_URL = "https://openrouter.ai/api/v1"
MODEL = os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini")
STATE_KEY = "fab_messages"

SYSTEM_PROMPT = (
    "You are a friendly assistant inside an AI Language Tutor app. The learner is studying {language} "
    "at {level} level. Answer questions about the language, grammar, vocabulary, pronunciation and "
    "how to use the app. Keep replies short (under 120 words), encouraging and use simple markdown. "
    "When useful, give an example in {language} with its meaning."
)

CSS = """
<style>
/* the floating container: pinned to the bottom-right of the window */
.st-key-chatbot_fab{position:fixed;bottom:24px;right:24px;z-index:999990;width:auto !important;}
.st-key-chatbot_fab [data-testid="stPopover"]{width:auto !important;}

/* round launcher button */
.st-key-chatbot_fab [data-testid="stPopover"] button{
    width:64px !important;height:64px !important;min-height:64px !important;padding:0 !important;
    border-radius:50% !important;font-size:1.9rem !important;line-height:1 !important;
    box-shadow:0 12px 28px rgba(99,102,241,.45) !important;}
/* hide the little dropdown arrow inside the button */
.st-key-chatbot_fab [data-testid="stPopover"] button [data-testid="stIconMaterial"]{display:none !important;}

/* the dialog itself (rendered in a portal, so it can't be scoped by key) */
div[data-testid="stPopoverBody"]{
    width:min(400px,92vw) !important;min-width:0 !important;max-height:78vh !important;
    border-radius:18px !important;}
</style>
"""


def _clear() -> None:
    st.session_state[STATE_KEY] = []


def _api_key() -> str:
    names = list(KEY_NAMES) + [n for n in os.environ if "OPENROUTER" in n.upper() and "KEY" in n.upper()]
    for name in names:
        value = (os.getenv(name) or "").strip().strip('"').strip("'")
        if value:
            return value
    return ""


def _env_diagnosis() -> str:
    """Describe the .env file without revealing any secret values."""
    if not ENV_PATH.exists():
        return f"The file `{ENV_PATH}` does not exist. Move your `.env` to exactly that folder."
    raw = ENV_PATH.read_bytes()
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        return (f"`{ENV_PATH}` is saved as UTF-16, which Python can't read. "
                "Re-save it as UTF-8 (Notepad: Save As, Encoding: UTF-8).")
    names = []
    for line in raw.decode("utf-8", "ignore").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            names.append(line.split("=", 1)[0].replace("export ", "").strip())
    return (f"`{ENV_PATH}` was found and contains these variable names: "
            f"{', '.join(names) or '(none)'}. I need `OPENROUTER_API_KEY` with a non-empty value.")


def _ask(messages: list[dict], language: str, level: str) -> str:
    key = _api_key()
    if not key:
        return "⚠️ No API key found. " + _env_diagnosis() + " After fixing it, stop and restart Streamlit."
    try:
        from openai import OpenAI

        if key.startswith("sk-or-"):  # OpenRouter key
            client = OpenAI(api_key=key, base_url=BASE_URL, default_headers={"X-Title": "AI Language Tutor"})
            model = MODEL
        else:  # a real OpenAI key: use OpenAI directly (it doesn't accept the "openai/" prefix)
            client = OpenAI(api_key=key)
            model = MODEL.split("/", 1)[-1]
        resp = client.chat.completions.create(
            model=model,
            max_tokens=500,
            messages=[{"role": "system", "content": SYSTEM_PROMPT.format(language=language, level=level)}]
            + messages[-12:],
        )
        return resp.choices[0].message.content or "(empty reply)"
    except Exception as exc:  # bad key, wrong model id, network, rate limit...
        return f"⚠️ Couldn't reach the AI service ({exc.__class__.__name__}). Please try again."


def render_floating_chatbot() -> None:
    user = st.session_state.get("user") or {}
    language = user.get("preferred_language") or "English"
    level = user.get("proficiency_level") or "Intermediate"
    msgs = st.session_state.setdefault(STATE_KEY, [])

    st.markdown(CSS, unsafe_allow_html=True)

    with st.container(key="chatbot_fab"):
        with st.popover("💬"):  # closed until the user clicks the icon
            head, clear = st.columns([3, 1.3])
            head.markdown(f"**🤖 Tutor Assistant**  \n<small>{language} · {level}</small>",
                          unsafe_allow_html=True)
            if msgs:
                clear.button("Clear", key="fab_clear", on_click=_clear, use_container_width=True)

            box = st.container(height=320, border=True)
            with box:
                if not msgs:
                    st.caption(f"Hi! Ask me anything about {language} 👋")
                for m in msgs:
                    with st.chat_message(m["role"], avatar="🧑‍🎓" if m["role"] == "user" else "🤖"):
                        st.markdown(m["content"])

            with st.form("fab_form", clear_on_submit=True, border=False):
                text = st.text_input("Message", placeholder="Type your message...",
                                     label_visibility="collapsed")
                sent = st.form_submit_button("Send ➤", use_container_width=True)

            if sent and text.strip():
                msgs.append({"role": "user", "content": text.strip()})
                with box:
                    with st.chat_message("user", avatar="🧑‍🎓"):
                        st.markdown(text.strip())
                    with st.chat_message("assistant", avatar="🤖"):
                        with st.spinner("Thinking..."):
                            reply = _ask(msgs, language, level)
                        st.markdown(reply)
                msgs.append({"role": "assistant", "content": reply})