import streamlit as st
from tutor import get_ai_response
from database import log_user_activity

st.set_page_config(page_title="Quiz Practice", page_icon="❓", layout="wide")

if not st.session_state.get("logged_in", False):
    st.warning("Please log in from the home page first.")
    st.stop()

user = st.session_state.user
lang = user["preferred_language"]
level = user["proficiency_level"]

st.title(f"❓ {lang} Quiz Practice")
st.markdown(f"Test your {level}-level knowledge with interactive AI-generated quiz questions.")

st.markdown("<br>", unsafe_allow_html=True)

if "current_quiz" not in st.session_state:
    st.session_state.current_quiz = None

col_ctrl, col_display = st.columns([1, 2])

with col_ctrl:
    st.subheader("Quiz Controller")
    if st.button("✨ Generate New Quiz Question", use_container_width=True):
        system_prompt = (
            f"Create a single {level}-level multiple-choice quiz question in {lang}. "
            "Include 4 options labeled A, B, C, D. Do not reveal the correct answer in the question text."
        )
        with st.spinner("Creating question..."):
            st.session_state.current_quiz = get_ai_response(system_prompt, "Generate quiz question.")
            log_user_activity(user["id"], "Quiz", "Generated new question")
            st.rerun()

with col_display:
    st.subheader("Question Challenge")
    if st.session_state.current_quiz:
        st.markdown(st.session_state.current_quiz)
        st.markdown("---")
        
        user_answer = st.text_input("Your Answer (e.g., A, B, C, or D):")
        
        if st.button("Submit Answer", use_container_width=True):
            if user_answer.strip():
                eval_prompt = (
                    f"Evaluate the student's answer '{user_answer}' for the quiz question presented above. "
                    "Grade it as Correct or Incorrect, explain why in detail, and provide the correct answer."
                )
                with st.spinner("Grading answer..."):
                    evaluation = get_ai_response(eval_prompt, user_answer)
                    st.markdown("### Evaluation Results")
                    st.markdown(evaluation)
                    log_user_activity(user["id"], "Quiz Answer", f"Answered: {user_answer}")
            else:
                st.warning("Please enter your answer.")
    else:
        st.info("Click **'Generate New Quiz Question'** on the left to start testing your knowledge!")