import streamlit as st
import os
from dotenv import load_dotenv
from openai import OpenAI
from database import increment_user_progress

# Load environment variables from .env file
load_dotenv()

st.set_page_config(page_title="Grammar Help", page_icon="📖", layout="wide")

# Ensure user is logged in
if not st.session_state.get("logged_in", False):
    st.warning("⚠️ Please log in from the home page to access Grammar Help.")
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
st.title(f"📖 Grammar Tutor — {target_lang}")
st.markdown(f"Master the grammar rules of **{target_lang}** tailored to your **{proficiency}** level. Learn rules or check your sentences instantly!")
st.divider()

# Interactive Tabs for Grammar
tab_explain, tab_check = st.tabs(["💡 Explain a Concept", "✍️ Check My Sentence"])

with tab_explain:
    concept = st.text_input("Enter a grammar topic or question (e.g., Verb conjugations, Past tense, Articles):", "Present tense regular verbs")
    
    if st.button("✨ Explain Concept", use_container_width=True):
        if not client or not client.api_key:
            st.error("API key is missing. Please check your `.env` file or Streamlit secrets configuration.")
        else:
            with st.spinner(f"Generating explanation for '{concept}' in {target_lang}..."):
                prompt = f"""
                Explain the grammar concept "{concept}" in {target_lang} for a {proficiency} level learner.
                Provide clear rules, examples with English translations, and common pitfalls to avoid.
                """
                try:
                    response = client.chat.completions.create(
                        model="openai/gpt-4o-mini",
                        messages=[
                            {"role": "system", "content": "You are an expert multilingual grammar tutor."},
                            {"role": "user", "content": prompt}
                        ],
                        temperature=0.7
                    )
                    explanation = response.choices[0].message.content
                    st.markdown("### 📝 Grammar Explanation")
                    st.markdown(explanation)

                    # Update database progress
                    increment_user_progress(
                        user_id=user_id,
                        language=target_lang,
                        lessons_add=1,
                        study_time_add=0.25
                    )
                    st.success("🎉 Progress saved! +1 lesson and +15 mins study time added to your Dashboard.")
                except Exception as e:
                    st.error(f"Error generating explanation: {e}")

with tab_check:
    user_sentence = st.text_area(f"Type or paste a sentence in {target_lang} to check for grammar errors:")
    
    if st.button("🔍 Check Grammar", use_container_width=True):
        if not client or not client.api_key:
            st.error("API key is missing. Please check your `.env` file or secrets configuration.")
        elif not user_sentence.strip():
            st.warning("Please enter a sentence first.")
        else:
            with st.spinner("Analyzing grammar and sentence structure..."):
                prompt = f"""
                Analyze the following sentence written in {target_lang} by a {proficiency} level learner:
                "{user_sentence}"
                
                Provide:
                1. Corrected version (if any errors exist)
                2. Detailed breakdown of corrections made
                3. Encouraging feedback
                """
                try:
                    response = client.chat.completions.create(
                        model="openai/gpt-4o-mini",
                        messages=[
                            {"role": "system", "content": "You are a supportive language correction tutor."},
                            {"role": "user", "content": prompt}
                        ],
                        temperature=0.7
                    )
                    correction = response.choices[0].message.content
                    st.markdown("### 🔍 Grammar Analysis & Correction")
                    st.markdown(correction)

                    # Update database progress
                    increment_user_progress(
                        user_id=user_id,
                        language=target_lang,
                        lessons_add=1,
                        study_time_add=0.25
                    )
                    st.success("🎉 Progress saved! +1 lesson and +15 mins study time added to your Dashboard.")
                except Exception as e:
                    st.error(f"Error checking grammar: {e}")