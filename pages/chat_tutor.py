import streamlit as st
import os
from dotenv import load_dotenv
from openai import OpenAI
from database import increment_user_progress

# Load environment variables from .env file
load_dotenv()

st.set_page_config(page_title="AI Chat Tutor", page_icon="💬", layout="wide")

# Ensure user is logged in
if not st.session_state.get("logged_in", False):
    st.warning("⚠️ Please log in from the home page to access the AI Chat Tutor.")
    st.stop()

st.markdown("""
    <style>
    [data-testid="stChatInput"] {
        background: linear-gradient(135deg, #6d28d9 0%, #9333ea 100%);
        border-radius: 14px;
        border: 1px solid #c4b5fd;
        padding: 2px 6px;
        box-shadow: 0 4px 12px rgba(109, 40, 217, 0.18);
    }

    [data-testid="stChatInput"] > div {
        background-color: transparent !important;
        border: none !important;
    }

    [data-testid="stChatInput"] textarea {
        color: #ffffff !important;
        background-color: transparent !important;
    }

    [data-testid="stChatInput"] textarea::placeholder {
        color: #ede9fe !important;
        opacity: 0.85;
    }

    [data-testid="stChatInput"] button {
        color: #ffffff !important;
    }
    </style>
""", unsafe_allow_html=True)
# -----------------------------------------

user = st.session_state.user

user = st.session_state.user
user_id = user.get("id")
target_lang = user.get("preferred_language", "Spanish")
proficiency = user.get("proficiency_level", "Beginner")

# Safely get API key
api_key = ""
try:
    if "OPENAI_API_KEY" in st.secrets:
        api_key = st.secrets["OPENAI_API_KEY"]
except Exception:
    pass

if not api_key:
    api_key = os.environ.get("OPENAI_API_KEY", "")

# Initialize OpenAI client configured for OpenRouter
client = OpenAI(
    api_key=api_key,
    base_url="https://openrouter.ai/api/v1"
) if api_key else None

# Header Section
st.title(f"💬 AI Chat Tutor — {target_lang}")
st.markdown(f"Practice natural conversations in **{target_lang}** with your AI tutor. Tailored to your **{proficiency}** level.")
st.divider()

# Initialize chat history in session state specific to user/language
chat_session_key = f"chat_history_{user_id}_{target_lang}"
if chat_session_key not in st.session_state:
    st.session_state[chat_session_key] = [
        {"role": "system", "content": f"You are a friendly, expert language tutor helping a {proficiency} student practice conversational {target_lang}. Correct mistakes gently, provide English translations when helpful, and keep the conversation engaging."}
    ]
    st.session_state[chat_session_key].append(
        {"role": "assistant", "content": f"Hello! Let's practice speaking {target_lang}. Select a topic from the right or type a message below to begin!"}
    )

# --- Layout: Split Screen (Chat on Left, Suggestions on Right) ---
chat_col, right_panel = st.columns([3, 1])

selected_prompt = None

with right_panel:
    st.markdown("### 💡 Quick Scenarios")
    st.markdown("<span style='font-size:0.8rem; color:#64748b;'>Click a prompt to instantly start practicing:</span>", unsafe_allow_html=True)
    
    scenarios = [
        f"👋 Introduce yourself in {target_lang}",
        f"☕ Order coffee and pastries at a café",
        f"🏨 Check into a hotel and ask about amenities",
        f"🚕 Ask for directions to the nearest train station",
        f"🍎 Go grocery shopping and ask for prices",
        f"🛠️ Correct my grammar and explain mistakes"
    ]
    
    for scenario in scenarios:
        if st.button(scenario, use_container_width=True, key=f"scen_{scenario}"):
            selected_prompt = scenario.split(" ", 1)[1] if " " in scenario else scenario

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("### ⚙️ Tutor Settings")
    st.markdown(f"**Target:** {target_lang}")
    st.markdown(f"**Level:** {proficiency}")
    
    if st.button("🧹 Clear Chat History", use_container_width=True):
        st.session_state[chat_session_key] = [
            {"role": "system", "content": f"You are a friendly, expert language tutor helping a {proficiency} student practice conversational {target_lang}."},
            {"role": "assistant", "content": f"Chat cleared! How would you like to practice {target_lang} now?"}
        ]
        st.rerun()

with chat_col:
    # Render all existing chat messages sequentially
    for message in st.session_state[chat_session_key]:
        if message["role"] != "system":
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

# Place st.chat_input() OUTSIDE the columns so Streamlit pins it cleanly to the bottom of the page
chat_input_val = st.chat_input(f"Type your message in {target_lang} or English...")
user_prompt = chat_input_val or selected_prompt

if user_prompt:
    if not client or not client.api_key:
        st.error("API key is missing. Please check your `.env` file or Streamlit secrets configuration.")
    else:
        # Append user message to history
        st.session_state[chat_session_key].append({"role": "user", "content": user_prompt})
        
        with chat_col:
            with st.chat_message("user"):
                st.markdown(user_prompt)

            with st.chat_message("assistant"):
                with st.spinner("AI tutor is typing..."):
                    try:
                        response = client.chat.completions.create(
                            model="openai/gpt-4o-mini",
                            messages=st.session_state[chat_session_key],
                            temperature=0.7
                        )
                        assistant_reply = response.choices[0].message.content
                        st.markdown(assistant_reply)
                        
                        # Append assistant response to history
                        st.session_state[chat_session_key].append({"role": "assistant", "content": assistant_reply})
                        
                        # Log progress
                        increment_user_progress(
                            user_id=user_id,
                            language=target_lang,
                            lessons_add=0.25,
                            study_time_add=0.15
                        )
                        # Rerun so the new messages render cleanly inside the chat history above the pinned input box
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error communicating with AI tutor: {e}")


