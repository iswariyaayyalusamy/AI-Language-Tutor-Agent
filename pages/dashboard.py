import streamlit as st
from database import update_user_preferences, get_user_progress

st.set_page_config(page_title="Dashboard", page_icon="📊", layout="wide")

if not st.session_state.get("logged_in", False):
    st.warning("Please log in from the home page first.")
    st.stop()

user = st.session_state.user
user_id = user.get("id")

# Custom Layout Styling
st.markdown("""
    <style>
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        border: 1px solid #e2e8f0;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    </style>
""", unsafe_allow_html=True)

ALL_LANGUAGES = ["Spanish", "French", "German", "Japanese", "Hindi", "Tamil"]

current_lang = user.get("preferred_language", "Spanish")
if current_lang not in ALL_LANGUAGES:
    current_lang = "Spanish"

current_index = ALL_LANGUAGES.index(current_lang)

# Top Sub-Navigation / Header Bar
col_h1, col_h2 = st.columns([4, 1])
with col_h1:
    st.title(f"📊 Dashboard: {user.get('username')}")
    st.markdown(f"Tracking your fluency and milestones for **{current_lang}**.")
with col_h2:
    selected_lang = st.selectbox(
        "Language", 
        options=ALL_LANGUAGES, 
        index=current_index, 
        label_visibility="collapsed",
        key="dashboard_lang_dropdown"
    )
    
    if selected_lang != current_lang:
        user["preferred_language"] = selected_lang
        update_user_preferences(user_id, selected_lang, user.get("proficiency_level", "Beginner"))
        st.success(f"Switched context to {selected_lang}!")
        st.rerun()

st.markdown("<br>", unsafe_allow_html=True)

# Fetch stats from SQLite database for this user and language
stats = get_user_progress(user_id, current_lang)

# Metrics Grid
m1, m2, m3, m4 = st.columns(4)
with m1:
    st.markdown(f"""
        <div class="metric-card">
            <div style="color: #64748b; font-size: 0.85rem; font-weight: 600;">Lessons ({current_lang})</div>
            <div style="font-size: 1.8rem; font-weight: 800; color: #1e293b;">{stats['lessons']}</div>
            <div style="color: #10b981; font-size: 0.75rem;">Stored in Database</div>
        </div>
    """, unsafe_allow_html=True)
with m2:
    st.markdown(f"""
        <div class="metric-card">
            <div style="color: #64748b; font-size: 0.85rem; font-weight: 600;">Quiz Score ({current_lang})</div>
            <div style="font-size: 1.8rem; font-weight: 800; color: #1e293b;">{stats['quiz_score']}%</div>
            <div style="color: #10b981; font-size: 0.75rem;">Level: {user.get('proficiency_level', 'Beginner')}</div>
        </div>
    """, unsafe_allow_html=True)
with m3:
    st.markdown(f"""
        <div class="metric-card">
            <div style="color: #64748b; font-size: 0.85rem; font-weight: 600;">Learning Streak</div>
            <div style="font-size: 1.8rem; font-weight: 800; color: #1e293b;">{stats['streak']} Days</div>
            <div style="color: #64748b; font-size: 0.75rem;">Active streak</div>
        </div>
    """, unsafe_allow_html=True)
with m4:
    st.markdown(f"""
        <div class="metric-card">
            <div style="color: #64748b; font-size: 0.85rem; font-weight: 600;">Study Time ({current_lang})</div>
            <div style="font-size: 1.8rem; font-weight: 800; color: #1e293b;">{stats['study_time']} hrs</div>
            <div style="color: #10b981; font-size: 0.75rem;">Logged time</div>
        </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Charts & Breakdown Section
chart_col, skill_col = st.columns([2, 1])
with chart_col:
    st.subheader(f"Progress Trend — {current_lang}")
    st.line_chart([40, 50, 60, 65, 75, stats['quiz_score'] if stats['quiz_score'] > 0 else 70])

with skill_col:
    st.subheader(f"Skills Breakdown ({current_lang})")
    st.progress(0.90, text="Vocabulary (90%)")
    st.progress(0.80, text="Grammar (80%)")
    st.progress(0.70, text="Speaking (70%)")
    st.progress(0.85, text="Listening (85%)")
