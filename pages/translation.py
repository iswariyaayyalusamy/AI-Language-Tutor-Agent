import streamlit as st
from tutor import get_ai_response
from database import log_user_activity

st.set_page_config(page_title="Sentence Transformation & Translation", page_icon="🔄", layout="wide")

if not st.session_state.get("logged_in", False):
    st.warning("Please log in from the home page first.")
    st.stop()

user = st.session_state.user
target_lang = user["preferred_language"]  # Automatically fetched from user's selected language!

st.title(f"🔄 Sentence Transformation to {target_lang}")
st.markdown(f"Enter any sentence in English, and the AI will instantly transform and translate it into your target language (**{target_lang}**).")

st.markdown("<br>", unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    st.subheader("Your Input Sentence")
    input_sentence = st.text_area(
        "Enter sentence in English:",
        placeholder="e.g., Where is the nearest train station?",
        height=140
    )
    transform_btn = st.button("Transform & Translate ➔", use_container_width=True)

with col2:
    st.subheader(f"Translated into {target_lang}")
    
    if transform_btn:
        if input_sentence.strip():
            # System prompt instructs AI to convert the sentence into the user's selected language
            system_prompt = (
                f"You are an expert polyglot language assistant. Take the user's sentence and translate/transform it accurately into {target_lang}. "
                f"Provide your response in this clear format:\n"
                f"1. **Target Language ({target_lang}) Translation**\n"
                f"2. **Phonetic Pronunciation Guide** (how to read it out loud)\n"
                f"3. **Casual vs. Formal Usage**\n"
                f"4. **Word-by-Word Breakdown**"
            )
            with st.spinner(f"Transforming sentence into {target_lang}..."):
                response = get_ai_response(system_prompt, input_sentence)
                st.markdown(response)
                log_user_activity(user["id"], "Sentence Translation", f"Translated sentence to {target_lang}")
        else:
            st.warning("Please enter a sentence first.")
    else:
        st.info(f"Type your sentence on the left and click transform to see it converted into {target_lang}.")