import streamlit as st
import os
from dotenv import load_dotenv
from openai import OpenAI
from streamlit_mic_recorder import mic_recorder

# Load variables from .env file
load_dotenv()

# Safely check for st.secrets without triggering StreamlitSecretNotFoundError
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

# Page Configuration
st.set_page_config(page_title="Pronunciation Practice", page_icon="🎙️", layout="wide")

# Ensure user is logged in and retrieve their preferences
if "logged_in" not in st.session_state or not st.session_state.logged_in:
    st.warning("⚠️ Please log in from the home page to access Pronunciation Practice.")
    st.stop()

user = st.session_state.user
target_lang = user.get("preferred_language", "Spanish")
proficiency = user.get("proficiency_level", "Beginner")

# Header Section
st.title(f"🎙️ Pronunciation Practice — {target_lang}")
st.markdown(f"Practice speaking **{target_lang}** aloud. Record your voice to get instant AI feedback on your pronunciation and accent!")
st.divider()

# Sample phrases for practice based on target language
practice_phrases = {
    "Spanish": ["Hola, ¿cómo estás?", "Me gusta mucho aprender idiomas.", "Buenos días, ¿dónde está la estación?"],
    "French": ["Bonjour, comment ça va?", "J'apprends le français avec l'intelligence artificielle.", "Où est la boulangerie la plus proche?"],
    "German": ["Guten Tag, wie geht es Ihnen?", "Ich lerne gerne neue Sprachen.", "Wo ist der Bahnhof bitte?"],
    "Japanese": ["Konnichiwa, o-genki desu ka?", "Watashi wa nihongo o benkyou shite imasu.", "Eki wa doko desu ka?"],
    "Hindi": ["नमस्ते, आप कैसे हैं?", "मुझे भाषा सीखना बहुत पसंद है.", "स्टेशन कहाँ है?"],
    "Tamil": ["வணக்கம், எப்படி இருக்கிறீர்கள்?", "எனക്ക് புதிய மொழிகளைக் கற்கப் பிடிக்கிறது.", "நிலையம் எங்கே இருக்கிறது?"]
}

phrases = practice_phrases.get(target_lang, ["Hello, how are you?", "I love learning new languages."])

selected_phrase = st.selectbox("Choose a phrase to practice:", phrases)

st.markdown(f"### 🗣️ Target Phrase:\n> **{selected_phrase}**")
st.markdown("<br>", unsafe_allow_html=True)

st.markdown("#### 🔴 Record Your Voice")
# Capture browser audio via mic_recorder
audio_data = mic_recorder(
    start_prompt="Start Recording",
    stop_prompt="Stop Recording",
    key='pronunciation_recorder'
)

if audio_data:
    st.audio(audio_data['bytes'])
    st.success("Audio recorded successfully!")
    
    if st.button("✨ Analyze Pronunciation", use_container_width=True):
        if not client or not client.api_key:
            st.error("API key is missing. Please check your `.env` file or secrets configuration.")
        else:
            with st.spinner("Analyzing your pronunciation and tone..."):
                prompt = f"""
                The user is practicing pronunciation in {target_lang} for the phrase: "{selected_phrase}".
                Their proficiency level is {proficiency}. 
                They have recorded their voice successfully. Provide an encouraging evaluation guide on how a native {target_lang} speaker would pronounce this phrase, breaking down common phonetic traps, syllable stress, and tips for improvement.
                """
                
                try:
                    response = client.chat.completions.create(
                        model="openai/gpt-4o-mini",
                        messages=[
                            {"role": "system", "content": "You are an expert speech and language tutor."},
                            {"role": "user", "content": prompt}
                        ],
                        temperature=0.7
                    )
                    feedback = response.choices[0].message.content
                    
                    st.markdown("### 📊 AI Pronunciation Feedback")
                    st.markdown(feedback)
                except Exception as e:
                    st.error(f"Error analyzing pronunciation: {e}")