import streamlit as st
from database import get_all_users, set_user_restrictions

st.set_page_config(page_title="Admin Panel", page_icon="🛡️", layout="wide")

# 1. Strict Role Guard
user = st.session_state.get("user")
if not st.session_state.get("logged_in") or not user:
    st.warning("⚠️ Please log in first.")
    st.stop()

if user.get("role") != "admin":
    st.error("🚫 Access Denied: Administrator privileges are required to view this page.")
    st.stop()

st.title("🛡️ Admin Access & User Management")
st.markdown("Manage user roles (**Admin** / **User**), account status, and daily lesson restrictions.")
st.divider()

# 2. User Directory Overview
users = get_all_users()
st.subheader("👥 Registered Users")
st.dataframe(users, use_container_width=True, hide_index=True)

st.divider()

# 3. Update User Access & Restrictions
st.subheader("⚙️ Edit User Access & Limits")
user_map = {f"{u['id']} — {u['username']} ({u['role']})": u for u in users}
selected_label = st.selectbox("Select a user to manage:", options=list(user_map.keys()))
target = user_map[selected_label]

col1, col2, col3 = st.columns(3)

with col1:
    new_role = st.selectbox(
        "Role",
        options=["user", "admin"],
        index=0 if target["role"] == "user" else 1,
    )

with col2:
    new_active = st.checkbox("Account Active", value=target["is_active"])

with col3:
    new_limit = st.number_input(
        "Daily Lesson Limit (Users)",
        min_value=1,
        max_value=500,
        value=int(target["daily_lesson_limit"]),
    )

if st.button("💾 Save Access Settings", use_container_width=True):
    if target["id"] == user["id"] and (new_role != "admin" or not new_active):
        st.warning("You cannot remove your own admin access or deactivate your own account.")
    else:
        set_user_restrictions(target["id"], new_role, new_active, new_limit)
        st.success(f"Updated access settings for **{target['username']}**.")
        st.rerun()