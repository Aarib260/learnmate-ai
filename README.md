#  LearnMate AI

An AI-powered study assistant that turns your notes into an interactive learning experience. Upload a PDF, chat with it, generate quizzes and flashcards, and track your progress over time.

##  Features
-  **Progress dashboard** — Track your quizzes, scores and weak topics through our accuracy meter.
-  **Study streaks** — Stay motivated with daily streak tracking
-  **User accounts** — Secure login with per-user progress and history
-  **Sample document included** — Try the app instantly with no upload required

##  Services used in building this project
- **Frontend/Backend:** Streamlit
- **AI:** Google Gemma 
- **Vector Search:** ChromaDB + Sentence Transformers
- **PDF Processing:** PyPDF2
- **Authentication:** streamlit-authenticator


##  How to run locally.

1. Clone the repo
```bash
   git clone https://github.com/Aarib260/learnmate-ai.git
   cd learnmate-ai
```

2. Create a virtual environment using this method:
```bash
   python -m venv venv
   venv\Scripts\activate   # Windows
   source venv/bin/activate   # Mac/Linux
```

3. Install required dependencies to run this.
```bash
   pip install -r requirements.txt
```
OPENAI_API_KEY=sk-your-key-here
put your api key in a .env file, so the ai model can run.

5. Run the app
```bash
   streamlit run app.py
```





