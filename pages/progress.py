import streamlit as st
from database import get_user_activities

st.set_page_config(page_title="My Progress Report", page_icon="📈", layout="wide")

if not st.session_state.get("logged_in", False):
    st.warning("Please log in first.")
    st.stop()

user = st.session_state.user

col_h1, col_h2 = st.columns([4, 1])
with col_h1:
    st.title("🏆 My Progress Report")
    st.markdown("Your learning journey at a glance!")
with col_h2:
    st.selectbox("Timeframe", ["Last 30 Days", "Last 7 Days", "All Time"], label_visibility="collapsed")

st.markdown("<br>", unsafe_allow_html=True)

# Metrics Row
m1, m2, m3, m4 = st.columns(4)
with m1:
    st.metric("Lessons Completed", "24", "↑ +4")
with m2:
    st.metric("Average Score", "88%", "↑ +3%")
with m3:
    st.metric("Study Time", "8.5 hrs", "↑ +1.2 hrs")
with m4:
    st.metric("Current Streak", "12 Days", "🔥 On fire!")

st.markdown("<br>", unsafe_allow_html=True)

chart_col, badge_col = st.columns([2, 1])
with chart_col:
    st.subheader("Performance Trend")
    st.line_chart([70, 75, 78, 82, 85, 88])

with badge_col:
    st.subheader("Achievements")
    st.success("🏆 **12-Day Streak Unlocked!** You're on fire!")