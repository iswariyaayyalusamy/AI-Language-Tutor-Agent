# 🌍 AI Language Tutor Agent

## 1. Project Overview

The **AI Language Tutor Agent** is an AI-powered language learning application developed using Python. It acts as a personal language tutor that helps users improve their language skills through interactive conversations, grammar correction, vocabulary learning, sentence translation, and quizzes.

The application uses an AI model to provide personalized learning assistance based on the user's selected language, proficiency level, and learning mode.

## 2. Project Objectives

- Provide an interactive AI-based language learning experience.
- Help users improve grammar and sentence formation.
- Support vocabulary development.
- Enable real-time conversation practice.
- Translate sentences between languages.
- Generate quizzes for language practice.
- Provide personalized learning based on proficiency levels.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend development |
| Streamlit | Frontend development |
| OpenAI API | AI-powered responses |
| OpenAI Python SDK | AI model integration |
| Python-dotenv | Environment variable management |
| VS Code | Development environment |

## 4. Project Features

### 4.1 Language Selection
Users can select the language they want to learn:
- Spanish
- French
- German
- Japanese
- Hindi
- Tamil

### 4.2 Learning Levels
- Beginner
- Intermediate
- Advanced

### 4.3 AI Chat Tutor
Users can interact with the AI tutor and ask language-related questions.

### 4.4 Grammar Correction
Identifies grammar mistakes and provides corrected sentences with explanations.

### 4.5 Vocabulary Learning
Provides new vocabulary words, meanings, and example sentences.

### 4.6 Conversation Practice
Allows users to practice real-world conversations.

### 4.7 Sentence Translation
Helps translate sentences into the selected language.

### 4.8 Quiz Practice
Supports interactive language learning and practice questions.

## 5. Project Architecture

The application consists of three main components:

**Frontend – Streamlit**
- Language selection
- Learning level selection
- Chat interface
- AI response display

**Backend – Python**
- Tutor logic
- Prompt generation
- Conversation history management
- API integration

**AI Model – OpenAI API**
- Grammar explanations
- Sentence correction
- Translation
- Vocabulary generation
- Conversation assistance

## 6. Project Folder Structure

```text
AI_Language_Tutor/
│
├── app.py
├── tutor.py
├── requirements.txt
├── .env
├── .gitignore
│
└── venv/
```

### File Description

| File | Description |
|---|---|
| app.py | Streamlit frontend application |
| tutor.py | Python backend and AI tutor logic |
| requirements.txt | Required Python packages |
| .env | Stores the OpenAI API key |
| .gitignore | Excludes sensitive and unnecessary files |
| venv/ | Python virtual environment |

## 7. Installation and Setup

### Step 1: Install Python

Download Python from:

https://www.python.org/downloads/

### Step 2: Install VS Code

Download Visual Studio Code:

https://code.visualstudio.com/

### Step 3: Create Project Folder

Create a folder named:

```bash
AI_Language_Tutor
```

Open the folder in VS Code.

### Step 4: Create Virtual Environment

```bash
python -m venv venv
```

Activate the environment in Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Configure API Key

Create a `.env` file in the root project directory.

```text
OPENAI_API_KEY=your_api_key_here
```

Replace `your_api_key_here` with your own OpenAI API key.

Get an API key:

https://platform.openai.com/api-keys

**Important:** Never share your API key or upload your `.env` file to GitHub.

### Step 7: Run the Application

Execute the following command:

```bash
streamlit run app.py
```

The application will open in your browser:

```text
http://localhost:8501
```

## 8. Application Workflow

1. User opens the AI Language Tutor application.
2. Selects a language.
3. Chooses a learning level.
4. Selects a learning mode.
5. Enters a question in the chat interface.
6. Python backend processes the request.
7. OpenAI API generates an AI-powered response.
8. Streamlit displays the response.
9. User continues practicing with the AI tutor.

## 9. Example Interaction

**User Input:**

```text
I am go to school yesterday.
```

**AI Tutor Output:**

Correct Sentence:

"I went to school yesterday."

Explanation:

- "Yesterday" indicates past tense.
- The past tense of "go" is "went".
- "Am go" is incorrect in this sentence.

Practice Question:

Complete the sentence:

"I _____ to the market yesterday."

## 10. Future Enhancements

The following features can be added in future versions:

- Voice-based conversation practice.
- Speech recognition.
- Pronunciation evaluation.
- User registration and login.
- SQLite or MySQL database integration.
- Student learning progress dashboard.
- Personalized learning recommendations.
- Interactive quiz and scoring system.
- Daily learning goals and achievements.

## 11. Learning Outcomes

By developing this project, you will learn:

- Python programming.
- Frontend development using Streamlit.
- Backend development using Python.
- AI model integration using OpenAI API.
- Virtual environment management.
- API key configuration.
- Prompt engineering.
- Session state and conversation management.
- Building an end-to-end AI application.

## 12. Conclusion

The AI Language Tutor Agent demonstrates how artificial intelligence can make language learning more interactive and personalized. It combines Python, Streamlit, and the OpenAI API to create a beginner-friendly AI-powered learning assistant.

The project provides a foundation for developing advanced AI education applications with voice interaction, personalized learning, and progress tracking.

---

**Project Name:** AI Language Tutor Agent

**Category:** Artificial Intelligence / AI Agent

**Programming Language:** Python

**Frontend:** Streamlit

**Backend:** Python

**AI Integration:** OpenAI API