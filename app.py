import importlib.util
from pathlib import Path
import streamlit as st
from dotenv import load_dotenv
from database import init_db, register_user, authenticate_user, update_user_preferences
from chatbot_widget import render_floating_chatbot

# Load environment variables from .env file
load_dotenv()

# Initialize database
init_db()

st.set_page_config(
    page_title="AI Language Tutor Agent",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed"
)

BASE_DIR = Path(__file__).resolve().parent

# Custom Styling & CSS Overrides
st.markdown("""
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    .stApp {
        background-color: #f8fafc;
        font-family: 'sans-serif';
    }

    .hero-container {
        background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 50%, #3b82f6 100%);
        padding: 4rem 3rem;
        border-radius: 24px;
        color: white;
        margin-bottom: 2.5rem;
        box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1);
    }
    
    .hero-title {
        font-size: 3rem;
        font-weight: 800;
        line-height: 1.2;
        margin-bottom: 1rem;
    }
    
    .hero-subtitle {
        font-size: 1.25rem;
        color: #93c5fd;
        margin-bottom: 2rem;
    }

    /* Universal Gradient Button Styling */
    .stButton>button {
        background: linear-gradient(135deg, #6366f1 0%, #a855f7 50%, #ec4899 100%) !important;
        color: white !important;
        border-radius: 30px !important;
        font-weight: bold !important;
        border: none !important;
        padding: 0.5rem 1rem !important;
        font-size: 0.85rem !important;
        white-space: nowrap !important;
        box-shadow: 0 10px 15px -3px rgba(168, 85, 247, 0.4) !important;
        transition: transform 0.2s ease !important;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px) !important;
    }

    /* Popover Button Styling */
    [data-testid="stPopover"] button {
        background: linear-gradient(135deg, #6366f1 0%, #a855f7 50%, #ec4899 100%) !important;
        color: white !important;
        border-radius: 30px !important;
        font-weight: bold !important;
        border: none !important;
        padding: 0.5rem 1rem !important;
        font-size: 0.85rem !important;
        white-space: nowrap !important;
        box-shadow: 0 10px 15px -3px rgba(168, 85, 247, 0.4) !important;
    }
    
    [data-testid="stPopover"] button:hover {
        transform: translateY(-2px) !important;
        color: white !important;
    }

    /* Target and expand popover window width */
    [data-testid="stPopoverBody"] {
        width: 35vw !important;
        min-width: 380px !important;
    }
    
    /* Precise Active Tab Text & Underline Color Overrides */
    button[data-baseweb="tab"] {
        color: #64748b !important;
        font-weight: 600 !important;
    }
    
    button[data-baseweb="tab"] div, button[data-baseweb="tab"] p {
        color: #64748b !important;
    }

    button[data-baseweb="tab"][aria-selected="true"] {
        color: #6366f1 !important;
        font-weight: 700 !important;
    }
    
    button[data-baseweb="tab"][aria-selected="true"] div, button[data-baseweb="tab"][aria-selected="true"] p {
        color: #6366f1 !important;
        font-weight: 700 !important;
    }
    
    div[data-baseweb="tab-highlight"] {
        background-color: #6366f1 !important;
    }

    /* Text Selection Highlight Color */
    ::selection {
        background: #6366f1 !important;
        color: #ffffff !important;
    }

    .feature-card {
        background: white;
        padding: 2rem 1.5rem;
        border-radius: 16px;
        text-align: center;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
        border: 1px solid #e2e8f0;
        height: 100%;
    }

    .feature-icon {
        font-size: 2.5rem;
        margin-bottom: 1rem;
    }
    
    .feature-title {
        font-size: 1.1rem;
        font-weight: 700;
        color: #1e293b;
        margin-bottom: 0.5rem;
    }
    
    .feature-desc {
        font-size: 0.9rem;
        color: #64748b;
    }

        .info-section {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 16px;
        padding: 2rem;
        height: 100%;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
    }

    .info-section h3 {
        color: #1e293b;
        font-weight: 800;
        margin-bottom: 0.75rem;
    }

    .info-section p, .info-section li {
        color: #475569;
        font-size: 0.95rem;
        line-height: 1.7;
    }

    .info-section a {
        color: #4f46e5;
        text-decoration: none;
        font-weight: 600;
    }

    .contact-row {
        display: flex;
        gap: 0.75rem;
        align-items: center;
        margin: 0.7rem 0;
        color: #334155;
        font-size: 0.95rem;
    }

    .site-footer {
        text-align: center;
        color: #94a3b8;
        font-size: 0.8rem;
        margin: 2rem 0 1rem;
        border-top: 1px solid #e2e8f0;
        padding-top: 1rem;
    }

    .footer-banner {
        text-align: center;
        font-size: 1.5rem;
        font-weight: 700;
        color: #4f46e5;
        margin-top: 3rem;
        margin-bottom: 2rem;
        font-style: italic;
    }
    </style>
""", unsafe_allow_html=True)

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "user" not in st.session_state:
    st.session_state.user = None
if "needs_setup" not in st.session_state:
    st.session_state.needs_setup = False
if "current_page" not in st.session_state:
    st.session_state.current_page = "Home"

LANGUAGES = ["Spanish", "French", "German", "Japanese", "Hindi", "Tamil"]
LEVELS = ["Intermediate", "Advanced"]


def render_page_module(module_name: str, relative_path: str):
    file_path = BASE_DIR / relative_path
    if not file_path.exists():
        st.error(f"Page file not found: `{relative_path}`")
        return
    spec = importlib.util.spec_from_file_location(module_name, str(file_path))
    if spec and spec.loader:
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)


def main():
    # 2. LOGGED IN BUT NEEDS PREFERENCE SETUP
    if st.session_state.logged_in and st.session_state.needs_setup:
        st.title("🎯 Set Up Your Learning Preferences")
        st.markdown(f"Welcome, **{st.session_state.user['username']}**! Let's configure your learning profile before you start.")

        with st.form("setup_preferences_form"):
            selected_lang = st.selectbox("Select Target Learning Language", LANGUAGES)
            selected_level = st.selectbox("Select Proficiency Level", LEVELS)
            
            save_prefs = st.form_submit_button("Save & Enter Dashboard", use_container_width=True)

            if save_prefs:
                update_user_preferences(st.session_state.user["id"], selected_lang, selected_level)
                st.session_state.user["preferred_language"] = selected_lang
                st.session_state.user["proficiency_level"] = selected_level
                st.session_state.needs_setup = False
                st.success("Preferences saved successfully!")
                st.rerun()
        return

    # --- TOP HEADER NAVIGATION BAR ---
    if st.session_state.logged_in and st.session_state.user:
        user = st.session_state.user
        role = user.get("role", "user")
        is_admin = role == "admin"

        nav_items = [
            ("Home", "Home", "nav_home"),
            ("Dashboard", "Dashboard", "nav_dash"),
            ("AI Chat", "AI Chat", "nav_chat"),
            ("Grammar", "Grammar", "nav_gram"),
            ("Vocabulary", "Vocabulary", "nav_vocab"),
            ("Pronunc...", "Pronunciation", "nav_pron"),
            ("Progress", "Progress", "nav_prog"),
        ]
        if is_admin:
            nav_items.append(("Admin", "Admin", "nav_admin"))

        col_widths = [2.2] + [1.0] * len(nav_items) + [0.95]
        cols = st.columns(col_widths)

        with cols[0]:
            st.markdown(
                f"### 🎓 **AI Language Tutor**\n<span style='font-size:0.75rem; color:#64748b;'>Hi, {user['username']} ({role})</span>",
                unsafe_allow_html=True,
            )

        for idx, (btn_label, page_name, btn_key) in enumerate(nav_items, start=1):
            with cols[idx]:
                if st.button(btn_label, key=btn_key, use_container_width=True):
                    st.session_state.current_page = page_name
                    st.rerun()

        with cols[-1]:
            if st.button("Logout", key="nav_logout", use_container_width=True):
                st.session_state.logged_in = False
                st.session_state.user = None
                st.session_state.current_page = "Home"
                st.rerun()
    else:
        # Header for Visitors / Not Logged In
        h1, h2 = st.columns([5, 1])
        with h1:
            st.markdown("### 🎓 **AI Language Tutor**\n<span style='font-size:0.75rem; color:#64748b;'>Learn • Practice • Speak Better</span>", unsafe_allow_html=True)
        with h2:
            with st.popover("👤 Login/Signup", use_container_width=True):
                st.markdown("### 🔐 Account Portal")
                tab_login, tab_signup = st.tabs(["🔐 Login", "📝 Register"])

                with tab_login:
                    with st.form("login_form_popover"):
                        username = st.text_input("Username")
                        password = st.text_input("Password", type="password")
                        submit = st.form_submit_button("Login", use_container_width=True)

                        if submit:
                            auth_result = authenticate_user(username, password)
                            # Supports both (user_data, message) tuple and direct user_data dict
                            if isinstance(auth_result, tuple):
                                user_data, auth_msg = auth_result
                            else:
                                user_data, auth_msg = auth_result, "Invalid username or password."

                            if user_data:
                                st.session_state.logged_in = True
                                st.session_state.user = user_data
                                st.session_state.needs_setup = False
                                st.session_state.current_page = "Home"
                                st.success("Login successful!")
                                st.rerun()
                            else:
                                st.error(auth_msg or "Invalid username or password.")

                with tab_signup:
                    with st.form("signup_form_popover"):
                        new_user = st.text_input("Choose Username")
                        new_email = st.text_input("Email (Optional)")
                        reg_lang = st.selectbox("Preferred Target Language", LANGUAGES)
                        new_pass = st.text_input("Choose Password", type="password")
                        confirm_pass = st.text_input("Confirm Password", type="password")
                        
                        submit_su = st.form_submit_button("Create Account", use_container_width=True)

                        if submit_su:
                            if not new_user or not new_pass:
                                st.error("Username and password are required.")
                            elif new_pass != confirm_pass:
                                st.error("Passwords do not match!")
                            else:
                                email_val = new_email.strip() or f"{new_user.strip().lower()}@tutor.local"
                                success, msg = register_user(
                                    new_user.strip(),
                                    email_val,
                                    new_pass,
                                    reg_lang,
                                    "Intermediate",
                                )
                                if success:
                                    st.success("Account created successfully! Please switch to Login.")
                                else:
                                    st.error(msg)

    st.markdown("<br>", unsafe_allow_html=True)

    # --- PAGE ROUTING BASED ON TOP NAVIGATION SELECTION ---
    page = st.session_state.current_page
    is_admin = bool(st.session_state.logged_in and st.session_state.user and st.session_state.user.get("role") == "admin")

    if page == "Dashboard" and st.session_state.logged_in:
        render_page_module("dashboard", "pages/dashboard.py")

    elif page == "AI Chat" and st.session_state.logged_in:
        render_page_module("chat_tutor", "pages/chat_tutor.py")

    elif page == "Grammar" and st.session_state.logged_in:
        render_page_module("grammar", "pages/grammar.py")

    elif page == "Vocabulary" and st.session_state.logged_in:
        render_page_module("vocabulary", "pages/vocabulary.py")

    elif page == "Pronunciation" and st.session_state.logged_in:
        render_page_module("pronunciation", "pages/pronunciation.py")

    elif page == "Progress" and st.session_state.logged_in:
        render_page_module("progress", "pages/progress.py")

    elif page == "Admin" and st.session_state.logged_in:
        if is_admin:
            render_page_module("admin", "pages/admin.py")
        else:
            st.error("🚫 Access Denied: Admin privileges required.")

    else:
        # Home / Landing Page View
        hero_left, hero_right = st.columns([1.3, 1])
        
        with hero_left:
            st.markdown("""
                <div class="hero-container">
                    <div class="hero-title">Your Personal<br><span style="color: #60a5fa;">AI Language Tutor</span></div>
                    <div class="hero-subtitle">Learn any language with the power of AI!<br>Practice conversations, improve grammar, build vocabulary and speak with confidence.</div>
                </div>
            """, unsafe_allow_html=True)

        with hero_right:
            st.markdown("""
                <div style="background: radial-gradient(circle, rgba(59,130,246,0.3) 0%, rgba(15,23,42,0) 70%); padding: 3rem 2rem; text-align: center; border-radius: 24px;">
                    <div style="font-size: 5rem; margin-bottom: 1rem;">🤖📖</div>
                    <h3 style="color: white; font-weight: 700;">Interactive AI Engine Active</h3>
                    <p style="color: #93c5fd;">Login in the top right to start your journey.</p>
                </div>
            """, unsafe_allow_html=True)

        # Feature Cards Grid
        st.markdown("<br>", unsafe_allow_html=True)
        col1, col2, col3, col4, col5 = st.columns(5)

        with col1:
            st.markdown("""
                <div class="feature-card">
                    <div class="feature-icon">💬</div>
                    <div class="feature-title">AI Chat Tutor</div>
                    <div class="feature-desc">Get instant help</div>
                </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown("""
                <div class="feature-card">
                    <div class="feature-icon">📖</div>
                    <div class="feature-title">Grammar Help</div>
                    <div class="feature-desc">Fix and improve</div>
                </div>
            """, unsafe_allow_html=True)
        with col3:
            st.markdown("""
                <div class="feature-card">
                    <div class="feature-icon">📚</div>
                    <div class="feature-title">Vocabulary Builder</div>
                    <div class="feature-desc">Learn new words</div>
                </div>
            """, unsafe_allow_html=True)
        with col4:
            st.markdown("""
                <div class="feature-card">
                    <div class="feature-icon">🎙️</div>
                    <div class="feature-title">Pronunciation</div>
                    <div class="feature-desc">Speak with confidence</div>
                </div>
            """, unsafe_allow_html=True)
        with col5:
            st.markdown("""
                <div class="feature-card">
                    <div class="feature-icon">📊</div>
                    <div class="feature-title">Track Progress</div>
                    <div class="feature-desc">See your results</div>
                </div>
            """, unsafe_allow_html=True)

        st.markdown('<div class="footer-banner">Start your language journey today!</div>', unsafe_allow_html=True)

        # --- ABOUT US & CONTACT US ---
        st.markdown("<br>", unsafe_allow_html=True)
        about_col, contact_col = st.columns(2)

        with about_col:
            st.markdown(f"""
                <div class="info-section">
                    <h3>ℹ️ About Us</h3>
                    <p>AI Language Tutor is an AI-powered learning companion that helps you practice
                    conversations, fix grammar, build vocabulary and improve your pronunciation,
                    at your own pace and level.</p>
                    <ul>
                        <li>Languages: {", ".join(LANGUAGES)}</li>
                        <li>Instant AI feedback on your writing and speaking</li>
                        <li>Progress tracking with streaks and quiz scores</li>
                    </ul>
                </div>
            """, unsafe_allow_html=True)

        with contact_col:
            st.markdown("""
                <div class="info-section">
                    <h3>📬 Contact Us</h3>
                    <p>Questions, feedback or need help? We'd love to hear from you.</p>
                    <div class="contact-row">📧 <a href="mailto:support@example.com">support@example.com</a></div>
                    <div class="contact-row">📞 +91 00000 00000</div>
                    <div class="contact-row">📍 Your City, India</div>
                    <div class="contact-row">🕒 Mon – Sat, 9:00 AM – 6:00 PM IST</div>
                </div>
            """, unsafe_allow_html=True)

        st.markdown('<div class="site-footer">© 2026 AI Language Tutor. All rights reserved.</div>',
                    unsafe_allow_html=True)

    # Floating chatbot (bottom-right), only for logged-in users
    if st.session_state.logged_in and st.session_state.user:
        render_floating_chatbot()

if __name__ == "__main__":
    main()

# import importlib.util
# import os
# from pathlib import Path
# from dotenv import load_dotenv
# from openai import OpenAI
# import streamlit as st
# from database import init_db, register_user, authenticate_user, update_user_preferences

# # Load environment variables from .env file
# load_dotenv()

# # Initialize database
# init_db()

# st.set_page_config(
#     page_title="AI Language Tutor Agent",
#     page_icon="🎓",
#     layout="wide",
#     initial_sidebar_state="collapsed"
# )

# BASE_DIR = Path(__file__).resolve().parent

# TUTOR_PROMPTS = {
#     "Intermediate": (
#         "You are an encouraging AI Language Tutor for an Intermediate learner in {lang}. "
#         "Respond naturally in {lang}, use clear everyday vocabulary, give brief grammar or "
#         "phrasing tips in English when helpful, and ask one short follow-up question."
#     ),
#     "Advanced": (
#         "You are an expert AI Language Tutor for an Advanced learner in {lang}. "
#         "Respond fluently in {lang} using natural idioms and nuanced expressions, note "
#         "subtle stylistic improvements, and ask one thought-provoking follow-up question."
#     ),
# }

# FEATURE_ITEMS = [
#     {"icon": "💬", "title": "AI Chat Tutor", "desc": "Get instant help", "page": "AI Chat", "btn": "Open AI Chat"},
#     {"icon": "📖", "title": "Grammar Help", "desc": "Fix and improve", "page": "Grammar", "btn": "Open Grammar"},
#     {"icon": "📚", "title": "Vocabulary Builder", "desc": "Learn new words", "page": "Vocabulary", "btn": "Open Vocabulary"},
#     {"icon": "🎙️", "title": "Pronunciation", "desc": "Speak with confidence", "page": "Pronunciation", "btn": "Open Speak"},
#     {"icon": "📊", "title": "Track Progress", "desc": "See your results", "page": "Progress", "btn": "View Progress"},
# ]

# # Custom Styling & CSS Overrides
# st.markdown("""
#     <style>
#     #MainMenu {visibility: hidden;}
#     footer {visibility: hidden;}
#     header {visibility: hidden;}

#     .stApp {
#         background-color: #f8fafc;
#         font-family: 'sans-serif';
#         padding-bottom: 5rem;
#     }

#     .hero-container {
#         background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 50%, #3b82f6 100%);
#         padding: 4rem 3rem;
#         border-radius: 24px;
#         color: white;
#         margin-bottom: 2.5rem;
#         box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1);
#     }

#     .hero-title {
#         font-size: 3rem;
#         font-weight: 800;
#         line-height: 1.2;
#         margin-bottom: 1rem;
#     }

#     .hero-subtitle {
#         font-size: 1.25rem;
#         color: #93c5fd;
#         margin-bottom: 2rem;
#     }

#     /* Universal Gradient Button Styling */
#     .stButton>button {
#         background: linear-gradient(135deg, #6366f1 0%, #a855f7 50%, #ec4899 100%) !important;
#         color: white !important;
#         border-radius: 30px !important;
#         font-weight: bold !important;
#         border: none !important;
#         padding: 0.5rem 1rem !important;
#         font-size: 0.85rem !important;
#         white-space: nowrap !important;
#         box-shadow: 0 10px 15px -3px rgba(168, 85, 247, 0.4) !important;
#         transition: transform 0.2s ease !important;
#     }

#     .stButton>button:hover {
#         transform: translateY(-2px) !important;
#     }

#     /* Popover Button Styling */
#     [data-testid="stPopover"] button {
#         background: linear-gradient(135deg, #6366f1 0%, #a855f7 50%, #ec4899 100%) !important;
#         color: white !important;
#         border-radius: 30px !important;
#         font-weight: bold !important;
#         border: none !important;
#         padding: 0.5rem 1rem !important;
#         font-size: 0.85rem !important;
#         white-space: nowrap !important;
#         box-shadow: 0 10px 15px -3px rgba(168, 85, 247, 0.4) !important;
#     }

#     [data-testid="stPopover"] button:hover {
#         transform: translateY(-2px) !important;
#         color: white !important;
#     }

#     /* Target and expand popover window width */
#     [data-testid="stPopoverBody"] {
#         width: 35vw !important;
#         min-width: 380px !important;
#     }

#     /* Precise Active Tab Text & Underline Color Overrides */
#     button[data-baseweb="tab"] {
#         color: #64748b !important;
#         font-weight: 600 !important;
#     }

#     button[data-baseweb="tab"] div, button[data-baseweb="tab"] p {
#         color: #64748b !important;
#     }

#     button[data-baseweb="tab"][aria-selected="true"] {
#         color: #6366f1 !important;
#         font-weight: 700 !important;
#     }

#     button[data-baseweb="tab"][aria-selected="true"] div, button[data-baseweb="tab"][aria-selected="true"] p {
#         color: #6366f1 !important;
#         font-weight: 700 !important;
#     }

#     div[data-baseweb="tab-highlight"] {
#         background-color: #6366f1 !important;
#     }

#     /* Text Selection Highlight Color */
#     ::selection {
#         background: #6366f1 !important;
#         color: #ffffff !important;
#     }

#     .feature-card {
#         background: white;
#         padding: 1.75rem 1.25rem;
#         border-radius: 16px;
#         text-align: center;
#         box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
#         border: 1px solid #e2e8f0;
#         margin-bottom: 0.75rem;
#     }

#     .feature-icon {
#         font-size: 2.4rem;
#         margin-bottom: 0.75rem;
#     }

#     .feature-title {
#         font-size: 1.08rem;
#         font-weight: 700;
#         color: #1e293b;
#         margin-bottom: 0.4rem;
#     }

#     .feature-desc {
#         font-size: 0.88rem;
#         color: #64748b;
#     }

#     .info-box {
#         background: white;
#         padding: 2rem;
#         border-radius: 18px;
#         border: 1px solid #e2e8f0;
#         box-shadow: 0 4px 10px -2px rgba(15, 23, 42, 0.05);
#         height: 100%;
#     }

#     .info-heading {
#         font-size: 1.4rem;
#         font-weight: 800;
#         color: #0f172a;
#         margin-bottom: 0.75rem;
#     }

#     .info-text {
#         font-size: 0.96rem;
#         color: #475569;
#         line-height: 1.65;
#         margin-bottom: 0.75rem;
#     }

#     .footer-banner {
#         text-align: center;
#         font-size: 1.5rem;
#         font-weight: 700;
#         color: #4f46e5;
#         margin-top: 2.5rem;
#         margin-bottom: 1.5rem;
#         font-style: italic;
#     }

#     /* Floating Chatbot Button & Floating Dialog */
#     .float-bot-btn-marker, .float-bot-win-marker {
#         display: none;
#     }

#     div[data-testid="stVerticalBlock"]:has(> div > div > .float-bot-btn-marker) {
#         position: fixed !important;
#         right: 24px !important;
#         bottom: 24px !important;
#         width: 62px !important;
#         z-index: 99999 !important;
#     }

#     div[data-testid="stVerticalBlock"]:has(> div > div > .float-bot-btn-marker) button {
#         width: 62px !important;
#         height: 62px !important;
#         border-radius: 50% !important;
#         padding: 0 !important;
#         font-size: 1.5rem !important;
#     }

#     div[data-testid="stVerticalBlock"]:has(> div > div > .float-bot-win-marker) {
#         position: fixed !important;
#         right: 24px !important;
#         bottom: 24px !important;
#         width: 390px !important;
#         max-width: calc(100vw - 32px) !important;
#         background: #0f172a !important;
#         color: #f8fafc !important;
#         border: 1px solid #6366f1 !important;
#         border-radius: 18px !important;
#         padding: 14px 16px 12px 16px !important;
#         box-shadow: 0 20px 40px rgba(15, 23, 42, 0.35) !important;
#         z-index: 99999 !important;
#     }

#     .float-bot-header {
#         background: linear-gradient(135deg, #1e3a8a 0%, #4f46e5 100%);
#         color: #ffffff;
#         padding: 10px 12px;
#         border-radius: 12px;
#         margin-bottom: 8px;
#         font-weight: 700;
#     }
#     </style>
# """, unsafe_allow_html=True)

# if "logged_in" not in st.session_state:
#     st.session_state.logged_in = False
# if "user" not in st.session_state:
#     st.session_state.user = None
# if "needs_setup" not in st.session_state:
#     st.session_state.needs_setup = False
# if "current_page" not in st.session_state:
#     st.session_state.current_page = "Home"
# if "pending_page" not in st.session_state:
#     st.session_state.pending_page = None
# if "float_bot_open" not in st.session_state:
#     st.session_state.float_bot_open = False

# LANGUAGES = ["Spanish", "French", "German", "Japanese", "Hindi", "Tamil"]
# LEVELS = ["Intermediate", "Advanced"]


# def _get_openrouter_client() -> OpenAI:
#     api_key = (
#         st.secrets.get("OPENAI_API_KEY")
#         if "OPENAI_API_KEY" in st.secrets
#         else os.getenv("OPENAI_API_KEY")
#     )
#     if not api_key:
#         raise ValueError("Missing OPENAI_API_KEY in .env or st.secrets.")
#     return OpenAI(base_url="https://openrouter.ai/api/v1", api_key=api_key)


# def render_page_module(module_name: str, relative_path: str):
#     file_path = BASE_DIR / relative_path
#     if not file_path.exists():
#         st.error(f"Page file not found: `{relative_path}`")
#         return
#     spec = importlib.util.spec_from_file_location(module_name, str(file_path))
#     if spec and spec.loader:
#         mod = importlib.util.module_from_spec(spec)
#         spec.loader.exec_module(mod)


# def handle_feature_navigation(target_page: str):
#     if st.session_state.logged_in:
#         st.session_state.current_page = target_page
#         st.rerun()
#     else:
#         st.session_state.pending_page = target_page
#         st.toast("Please login from the top-right portal to open this module.")


# def render_floating_chatbot():
#     # Closed by default: show only the floating button on the bottom-right
#     if not st.session_state.float_bot_open:
#         with st.container():
#             st.markdown('<div class="float-bot-btn-marker"></div>', unsafe_allow_html=True)
#             if st.button("💬", key="floating_chatbot_launcher", help="Open AI Chatbot"):
#                 st.session_state.float_bot_open = True
#                 st.rerun()
#         return

#     # Open state: floating chat dialog on the right side
#     with st.container():
#         st.markdown('<div class="float-bot-win-marker"></div>', unsafe_allow_html=True)

#         user = st.session_state.user or {}
#         lang = user.get("preferred_language", "Spanish")
#         level = user.get("proficiency_level", "Intermediate")
#         if level not in TUTOR_PROMPTS:
#             level = "Intermediate"

#         h_left, h_right = st.columns([5, 1])
#         with h_left:
#             st.markdown(
#                 f'<div class="float-bot-header">🤖 AI Chatbot • {lang} ({level})</div>',
#                 unsafe_allow_html=True,
#             )
#         with h_right:
#             if st.button("✖", key="close_floating_chatbot", help="Close Chatbot"):
#                 st.session_state.float_bot_open = False
#                 st.rerun()

#         if not st.session_state.logged_in:
#             st.info("Login from the top-right portal to chat with your personalized AI tutor.")
#             return

#         history_key = f"float_chat_{user.get('id', 'guest')}_{lang}_{level}"
#         if history_key not in st.session_state:
#             st.session_state[history_key] = [
#                 {"role": "system", "content": TUTOR_PROMPTS[level].format(lang=lang)}
#             ]

#         c_lvl, c_clr = st.columns([2.2, 1])
#         with c_lvl:
#             chosen_level = st.selectbox(
#                 "Level",
#                 LEVELS,
#                 index=LEVELS.index(level),
#                 label_visibility="collapsed",
#                 key="float_bot_level_sel",
#             )
#             if chosen_level != level and user.get("id"):
#                 update_user_preferences(user["id"], lang, chosen_level)
#                 st.session_state.user["proficiency_level"] = chosen_level
#                 st.session_state[history_key][0] = {
#                     "role": "system",
#                     "content": TUTOR_PROMPTS[chosen_level].format(lang=lang),
#                 }
#                 st.rerun()
#         with c_clr:
#             if st.button("Clear", key="float_bot_clear", use_container_width=True):
#                 st.session_state[history_key] = [st.session_state[history_key][0]]
#                 st.rerun()

#         msg_box = st.container(height=270, border=True)
#         with msg_box:
#             if len(st.session_state[history_key]) == 1:
#                 st.caption(f"Start practicing **{lang}** ({chosen_level})!")
#             for m in st.session_state[history_key][1:]:
#                 with st.chat_message(m["role"]):
#                     st.markdown(m["content"])

#         prompt = st.chat_input(f"Ask in {lang}...", key="float_bot_chat_input")
#         if prompt and prompt.strip():
#             st.session_state[history_key].append({"role": "user", "content": prompt.strip()})
#             try:
#                 client = _get_openrouter_client()
#                 resp = client.chat.completions.create(
#                     model="openai/gpt-4o-mini",
#                     messages=st.session_state[history_key],
#                     max_tokens=450,
#                 )
#                 reply = resp.choices[0].message.content
#                 st.session_state[history_key].append({"role": "assistant", "content": reply})
#                 st.rerun()
#             except Exception as exc:
#                 st.error(f"Chatbot error: {exc}")


# def render_about_and_contact():
#     st.markdown("<br>", unsafe_allow_html=True)
#     about_col, contact_col = st.columns([1.25, 1], gap="large")

#     with about_col:
#         st.markdown("""
#             <div class="info-box">
#                 <div class="info-heading">ℹ️ About Us</div>
#                 <p class="info-text">
#                     <b>AI Language Tutor Agent</b> helps learners move from passive memorization to real
#                     conversational fluency across <b>Spanish, French, German, Japanese, Hindi, and Tamil</b>.
#                 </p>
#                 <p class="info-text">
#                     Every session adapts to your <b>Intermediate</b> or <b>Advanced</b> level with guided chat,
#                     grammar corrections, vocabulary practice, pronunciation coaching, and progress tracking.
#                 </p>
#             </div>
#         """, unsafe_allow_html=True)

#     with contact_col:
#         st.markdown("""
#             <div class="info-box">
#                 <div class="info-heading">📬 Contact Us</div>
#                 <p class="info-text"><b>Support Email:</b> support@ailanguagetutor.edu</p>
#                 <p class="info-text"><b>Study Hours:</b> 24/7 AI Tutor • Live Support Mon–Sat, 9 AM – 6 PM</p>
#                 <p class="info-text"><b>Have a question or feedback?</b> Send a quick note below.</p>
#             </div>
#         """, unsafe_allow_html=True)

#         with st.form("home_contact_form", clear_on_submit=True):
#             c_name = st.text_input("Your Name")
#             c_email = st.text_input("Your Email")
#             c_msg = st.text_area("Message", height=80)
#             if st.form_submit_button("Send Message", use_container_width=True):
#                 if c_name.strip() and c_msg.strip():
#                     st.success("Thanks for reaching out! Your message has been received.")
#                 else:
#                     st.error("Please enter your name and a message.")


# def main():
#     # 2. LOGGED IN BUT NEEDS PREFERENCE SETUP
#     if st.session_state.logged_in and st.session_state.needs_setup:
#         st.title("🎯 Set Up Your Learning Preferences")
#         st.markdown(f"Welcome, **{st.session_state.user['username']}**! Let's configure your learning profile before you start.")

#         with st.form("setup_preferences_form"):
#             selected_lang = st.selectbox("Select Target Learning Language", LANGUAGES)
#             selected_level = st.selectbox("Select Proficiency Level", LEVELS)

#             save_prefs = st.form_submit_button("Save & Continue to Home", use_container_width=True)

#             if save_prefs:
#                 update_user_preferences(st.session_state.user["id"], selected_lang, selected_level)
#                 st.session_state.user["preferred_language"] = selected_lang
#                 st.session_state.user["proficiency_level"] = selected_level
#                 st.session_state.needs_setup = False
#                 st.session_state.current_page = "Home"
#                 st.success("Preferences saved successfully!")
#                 st.rerun()
#         return

#     # --- TOP HEADER NAVIGATION BAR ---
#     if st.session_state.logged_in and st.session_state.user:
#         user = st.session_state.user
#         role = user.get("role", "user")
#         is_admin = role == "admin"

#         nav_items = [
#             ("Home", "Home", "nav_home"),
#             ("Dashboard", "Dashboard", "nav_dash"),
#             ("AI Chat", "AI Chat", "nav_chat"),
#             ("Grammar", "Grammar", "nav_gram"),
#             ("Vocabulary", "Vocabulary", "nav_vocab"),
#             ("Pronunc...", "Pronunciation", "nav_pron"),
#             ("Progress", "Progress", "nav_prog"),
#         ]
#         if is_admin:
#             nav_items.append(("Admin", "Admin", "nav_admin"))

#         col_widths = [2.2] + [1.0] * len(nav_items) + [0.95]
#         cols = st.columns(col_widths)

#         with cols[0]:
#             st.markdown(
#                 f"### 🎓 **AI Language Tutor**\n<span style='font-size:0.75rem; color:#64748b;'>Hi, {user['username']} ({role})</span>",
#                 unsafe_allow_html=True,
#             )

#         for idx, (btn_label, page_name, btn_key) in enumerate(nav_items, start=1):
#             with cols[idx]:
#                 if st.button(btn_label, key=btn_key, use_container_width=True):
#                     st.session_state.current_page = page_name
#                     st.rerun()

#         with cols[-1]:
#             if st.button("Logout", key="nav_logout", use_container_width=True):
#                 st.session_state.logged_in = False
#                 st.session_state.user = None
#                 st.session_state.pending_page = None
#                 st.session_state.current_page = "Home"
#                 st.rerun()
#     else:
#         # Header for Visitors / Not Logged In
#         h1, h2 = st.columns([5, 1])
#         with h1:
#             st.markdown("### 🎓 **AI Language Tutor**\n<span style='font-size:0.75rem; color:#64748b;'>Learn • Practice • Speak Better</span>", unsafe_allow_html=True)
#         with h2:
#             with st.popover("👤 Login/Signup", use_container_width=True):
#                 st.markdown("### 🔐 Account Portal")
#                 tab_login, tab_signup = st.tabs(["🔐 Login", "📝 Register"])

#                 with tab_login:
#                     with st.form("login_form_popover"):
#                         username = st.text_input("Username")
#                         password = st.text_input("Password", type="password")
#                         submit = st.form_submit_button("Login", use_container_width=True)

#                         if submit:
#                             auth_result = authenticate_user(username, password)
#                             if isinstance(auth_result, tuple):
#                                 user_data, auth_msg = auth_result
#                             else:
#                                 user_data, auth_msg = auth_result, "Invalid username or password."

#                             if user_data:
#                                 st.session_state.logged_in = True
#                                 st.session_state.user = user_data
#                                 st.session_state.needs_setup = False
#                                 st.session_state.current_page = st.session_state.pop("pending_page", None) or "Home"
#                                 st.success("Login successful!")
#                                 st.rerun()
#                             else:
#                                 st.error(auth_msg or "Invalid username or password.")

#                 with tab_signup:
#                     with st.form("signup_form_popover"):
#                         new_user = st.text_input("Choose Username")
#                         new_email = st.text_input("Email (Optional)")
#                         reg_lang = st.selectbox("Preferred Target Language", LANGUAGES)
#                         new_pass = st.text_input("Choose Password", type="password")
#                         confirm_pass = st.text_input("Confirm Password", type="password")

#                         submit_su = st.form_submit_button("Create Account", use_container_width=True)

#                         if submit_su:
#                             if not new_user or not new_pass:
#                                 st.error("Username and password are required.")
#                             elif new_pass != confirm_pass:
#                                 st.error("Passwords do not match!")
#                             else:
#                                 email_val = new_email.strip() or f"{new_user.strip().lower()}@tutor.local"
#                                 success, msg = register_user(
#                                     new_user.strip(),
#                                     email_val,
#                                     new_pass,
#                                     reg_lang,
#                                     "Intermediate",
#                                 )
#                                 if success:
#                                     st.success("Account created successfully! Please switch to Login.")
#                                 else:
#                                     st.error(msg)

#     st.markdown("<br>", unsafe_allow_html=True)

#     # --- PAGE ROUTING BASED ON TOP NAVIGATION SELECTION ---
#     page = st.session_state.current_page
#     is_admin = bool(st.session_state.logged_in and st.session_state.user and st.session_state.user.get("role") == "admin")

#     if page == "Dashboard" and st.session_state.logged_in:
#         render_page_module("dashboard", "pages/dashboard.py")

#     elif page == "AI Chat" and st.session_state.logged_in:
#         render_page_module("chat_tutor", "pages/chat_tutor.py")

#     elif page == "Grammar" and st.session_state.logged_in:
#         render_page_module("grammar", "pages/grammar.py")

#     elif page == "Vocabulary" and st.session_state.logged_in:
#         render_page_module("vocabulary", "pages/vocabulary.py")

#     elif page == "Pronunciation" and st.session_state.logged_in:
#         render_page_module("pronunciation", "pages/pronunciation.py")

#     elif page == "Progress" and st.session_state.logged_in:
#         render_page_module("progress", "pages/progress.py")

#     elif page == "Admin" and st.session_state.logged_in:
#         if is_admin:
#             render_page_module("admin", "pages/admin.py")
#         else:
#             st.error("🚫 Access Denied: Admin privileges required.")

#     else:
#         # Home / Landing Page View
#         hero_left, hero_right = st.columns([1.3, 1])

#         with hero_left:
#             st.markdown("""
#                 <div class="hero-container">
#                     <div class="hero-title">Your Personal<br><span style="color: #60a5fa;">AI Language Tutor</span></div>
#                     <div class="hero-subtitle">Learn any language with the power of AI!<br>Practice conversations, improve grammar, build vocabulary and speak with confidence.</div>
#                 </div>
#             """, unsafe_allow_html=True)

#         with hero_right:
#             st.markdown("""
#                 <div style="background: radial-gradient(circle, rgba(59,130,246,0.3) 0%, rgba(15,23,42,0) 70%); padding: 3rem 2rem; text-align: center; border-radius: 24px;">
#                     <div style="font-size: 5rem; margin-bottom: 1rem;">🤖📖</div>
#                     <h3 style="color: white; font-weight: 700;">Interactive AI Engine Active</h3>
#                     <p style="color: #93c5fd;">Login in the top right to start your journey.</p>
#                 </div>
#             """, unsafe_allow_html=True)

#         # Clickable Feature Columns Grid
#         st.markdown("<br>", unsafe_allow_html=True)
#         feat_cols = st.columns(len(FEATURE_ITEMS), gap="medium")

#         for idx, item in enumerate(FEATURE_ITEMS):
#             with feat_cols[idx]:
#                 st.markdown(f"""
#                     <div class="feature-card">
#                         <div class="feature-icon">{item["icon"]}</div>
#                         <div class="feature-title">{item["title"]}</div>
#                         <div class="feature-desc">{item["desc"]}</div>
#                     </div>
#                 """, unsafe_allow_html=True)
#                 if st.button(item["btn"], key=f"home_feat_btn_{idx}", use_container_width=True):
#                     handle_feature_navigation(item["page"])

#         # About Us & Contact Us at the Bottom of Home
#         render_about_and_contact()

#         st.markdown('<div class="footer-banner">Start your language journey today!</div>', unsafe_allow_html=True)

#     # Floating Chatbot Button & Dialog
#     render_floating_chatbot()


# if __name__ == "__main__":
#     main()