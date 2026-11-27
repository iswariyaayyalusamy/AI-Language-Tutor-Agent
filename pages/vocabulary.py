import streamlit as st
import os
from dotenv import load_dotenv
from openai import OpenAI
from database import increment_user_progress

# Load environment variables from .env file
load_dotenv()

st.set_page_config(page_title="Vocabulary Builder", page_icon="📚", layout="wide")

# Ensure user is logged in
if not st.session_state.get("logged_in", False):
    st.warning("⚠️ Please log in from the home page to access the Vocabulary Builder.")
    st.stop()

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
st.title(f"📚 Vocabulary Builder — {target_lang}")
st.markdown(f"Generate targeted vocabulary lists tailored to your **{proficiency}** level in **{target_lang}**.")
st.divider()

# Input controls for vocabulary topic
col1, col2 = st.columns([3, 1])
with col1:
    vocab_topic = st.text_input("Enter a topic or theme (e.g., Travel, Business, Food, Hobbies):", "Travel & Tourism")
with col2:
    num_words = st.selectbox("Number of words", [5, 10, 15], index=0)

st.markdown("<br>", unsafe_allow_html=True)

if st.button("✨ Generate Vocabulary List", use_container_width=True):
    if not client or not client.api_key:
        st.error("API key is missing. Please check your `.env` file or Streamlit secrets configuration.")
    else:
        with st.spinner(f"Generating {num_words} vocabulary words for '{vocab_topic}' in {target_lang}..."):
            prompt = f"""
            Generate a list of {num_words} useful vocabulary words for the topic "{vocab_topic}" in {target_lang}.
            The user's proficiency level is {proficiency}.
            Provide the output in a clear format with:
            1. Word in {target_lang} (with pronunciation guide / phonetic spelling)
            2. English Translation
            3. Example sentence in {target_lang} with its English translation
            
            Keep explanations encouraging and easy to read.
            """
            
            try:
                response = client.chat.completions.create(
                    model="openai/gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": "You are an expert multilingual language tutor."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.7
                )
                vocab_result = response.choices[0].message.content
                
                st.markdown("### 📖 Your Custom Vocabulary List")
                st.markdown(vocab_result)
                
                # Automatically increment user progress and study time in SQLite database
                increment_user_progress(
                    user_id=user_id,
                    language=target_lang,
                    lessons_add=1,       # Count as 1 completed vocabulary session/lesson
                    study_time_add=0.25  # Add 15 minutes (0.25 hrs) of study time
                )
                
                st.success("🎉 Progress saved! +1 lesson and +15 mins study time added to your Dashboard.")
                
            except Exception as e:
                st.error(f"Error generating vocabulary: {e}")