# 📚 LearnMate AI

An AI-powered study assistant that turns your notes into an interactive learning experience. Upload a PDF, chat with it, generate quizzes and flashcards, and track your progress over time.

## ✨ Features
- 💬 **Chat with your documents** — ask questions, get answers grounded in your actual notes (RAG with ChromaDB)
- 🧠 **AI-generated quizzes** — multiple choice, true/false, and short answer, with adjustable difficulty
- 🃏 **Flashcards** — auto-generated from your material, flip-to-reveal interaction
- 📊 **Progress dashboard** — track quizzes taken, accuracy, and weak topics
- 🔥 **Study streaks** — stay motivated with daily streak tracking
- 🎙️ **Voice input/output** — ask questions by speaking, hear answers read aloud
- 🔐 **User accounts** — secure login with per-user progress and history
- 📘 **Sample document included** — try the app instantly with no upload required

## 🛠️ Tech Stack
- **Frontend/Backend:** Streamlit
- **AI:** OpenAI API (GPT-4o-mini)
- **Vector Search / RAG:** ChromaDB + Sentence Transformers
- **PDF Processing:** PyPDF2
- **Authentication:** streamlit-authenticator
- **Voice:** SpeechRecognition, gTTS

## 🚀 Running Locally

1. Clone the repo
```bash
   git clone https://github.com/YOUR_USERNAME/learnmate-ai.git
   cd learnmate-ai
```

2. Create a virtual environment
```bash
   python -m venv venv
   venv\Scripts\activate   # Windows
   source venv/bin/activate   # Mac/Linux
```

3. Install dependencies
```bash
   pip install -r requirements.txt
```
OPENAI_API_KEY=sk-your-key-here

5. Run the app
```bash
   streamlit run app.py
```

## 📸 Demo
[Add a screenshot or screen recording link here]

## 🎯 Built For
[Your hackathon name here] — built solo in [X] days.

## 📄 License
MIT License — see LICENSE file for details.

4. Add your OpenAI API key in a `.env` file
