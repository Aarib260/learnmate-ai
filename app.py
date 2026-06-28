import streamlit as st
import os
from utils.rag import load_pdf_into_chroma, search_relevant_chunks, load_text_into_chroma
from utils.ai import ask_ai, generate_flashcards, generate_quiz, check_short_answer
from utils.progress import (
    load_progress, record_document_upload, record_quiz_result,
    get_accuracy, get_weak_topics
)
from utils.auth import get_authenticator, register_user

# Page Config
from PIL import Image

logo = Image.open("assets/logo.png")

st.set_page_config(
    page_title="LearnMate AI",
    page_icon=logo,
    layout="wide"
)

# ── Load custom CSS ──────────────────────────────────────────
def load_css(file_path):
    with open(file_path, encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css("assets/style.css")

# ── Authentication ────────────────────────────────────────────
authenticator, config = get_authenticator()

if "show_register" not in st.session_state:
    st.session_state.show_register = False

if not st.session_state.get("authentication_status"):

    if "auth_mode" not in st.session_state:
        st.session_state.auth_mode = "login"

    left, center, right = st.columns([1, 1.3, 1])

    with center:
        st.markdown("<div style='height: 40px'></div>", unsafe_allow_html=True)

        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            st.image("assets/logo.png", width=90)

        if st.session_state.auth_mode == "login":
            st.markdown(
                "<h2 style='text-align: center; margin-bottom: 0;'>Welcome back 👋</h2>",
                unsafe_allow_html=True
            )
            st.markdown(
                "<p style='text-align: center; color: #9999A3; margin-top: 4px;'>"
                "Continue your learning journey<br>with LearnMate AI</p>",
                unsafe_allow_html=True
            )

            st.markdown("<div style='height: 16px'></div>", unsafe_allow_html=True)

            with st.container():
                authenticator.login(location="main")

                if st.session_state.get("authentication_status") is False:
                    st.error("Username or Password Incorrect.")
                elif st.session_state.get("authentication_status") is None:
                    st.info("Please enter your username and password.")

            st.markdown(
                "<p style='text-align: center; color: #9999A3; margin-top: 16px;'>"
                "Don't have an account?</p>",
                unsafe_allow_html=True
            )
            if st.button("Sign up", use_container_width=True, key="switch_to_signup"):
                st.session_state.auth_mode = "signup"
                st.rerun()

        else:  # signup mode
            st.markdown(
                "<h2 style='text-align: center; margin-bottom: 0;'>Create your account ✨</h2>",
                unsafe_allow_html=True
            )
            st.markdown(
                "<p style='text-align: center; color: #9999A3; margin-top: 4px;'>"
                "Start learning smarter today</p>",
                unsafe_allow_html=True
            )

            st.markdown("<div style='height: 16px'></div>", unsafe_allow_html=True)

            new_name = st.text_input("Full Name", key="reg_name")
            new_email = st.text_input("Email", key="reg_email")
            new_username = st.text_input("Username", key="reg_username")
            new_password = st.text_input("Password", type="password", key="reg_password")

            if st.button("Create Account", use_container_width=True, key="create_account_btn"):
                if new_name and new_email and new_username and new_password:
                    success, msg = register_user(new_username, new_name, new_email, new_password)
                    if success:
                        st.success(msg)
                    else:
                        st.error(msg)
                else:
                    st.warning("Please fill in all fields.")

            st.markdown(
                "<p style='text-align: center; color: #9999A3; margin-top: 16px;'>"
                "Already have an account?</p>",
                unsafe_allow_html=True
            )
            if st.button("Log in", use_container_width=True, key="switch_to_login"):
                st.session_state.auth_mode = "login"
                st.rerun()

        st.markdown("<div style='height: 32px'></div>", unsafe_allow_html=True)

        # Feature preview
        st.markdown(
            "<p style='text-align: center; color: #6C5CE7; font-weight: 600; font-size: 13px; "
            "letter-spacing: 0.5px; text-transform: uppercase;'>Your AI Study Companion</p>",
            unsafe_allow_html=True
        )
        st.markdown("""
        <div class='feature-list'>
            <div>✓ Chat with PDFs</div>
            <div>✓ AI-generated quizzes</div>
            <div>✓ Smart flashcards</div>
            <div>✓ Voice assistant</div>
        </div>
        """, unsafe_allow_html=True)

    st.stop()  # stops execution here if not logged in
username = st.session_state["username"]

from utils.progress import update_streak
if "streak_updated_this_session" not in st.session_state:
    st.session_state.current_streak = update_streak(username)
    st.session_state.streak_updated_this_session = True

# ── Session states ─────────────────────────────────────────────
if "doc_text" not in st.session_state:
    st.session_state.doc_text = ""
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "flashcards" not in st.session_state:
    st.session_state.flashcards = []
if "quiz" not in st.session_state:
    st.session_state.quiz = []
if "quiz_answers" not in st.session_state:
    st.session_state.quiz_answers = {}
if "quiz_submitted" not in st.session_state:
    st.session_state.quiz_submitted = False
if "card_index" not in st.session_state:
    st.session_state.card_index = 0
if "card_flipped" not in st.session_state:
    st.session_state.card_flipped = False

# ── Sidebar Navigation ──────────────────────────────────────────
with st.sidebar:
    col1, col2 = st.columns([1, 4])
    with col1:
        st.image("assets/logo.png", width=32)
    with col2:
        st.markdown("##### LearnMate AI")

    st.caption(f"👋 {st.session_state['name']}")
    if st.session_state.get("current_streak", 0) > 0:
        st.markdown(f"🔥 **{st.session_state.current_streak} day streak**")
    st.divider()

    
    if "nav" not in st.session_state:
        st.session_state.nav = "💬 Chat"

    nav_items = ["💬 Chat", "🃏 Flashcards", "🧠 Quiz", "📊 Dashboard"]

    for item in nav_items:
        is_active = st.session_state.nav == item
        if st.button(
            item,
            use_container_width=True,
            key=f"navbtn_{item}",
            type="primary" if is_active else "secondary"
        ):
            st.session_state.nav = item
            st.rerun()

    nav = st.session_state.nav

    st.divider()
    st.markdown("**📄 Document**")

    uploaded_file = st.file_uploader("Upload PDF", type=["pdf"], label_visibility="collapsed")

    if uploaded_file:
        with st.spinner("Reading & indexing PDF... this may take 30 seconds"):
            text, num_chunks = load_pdf_into_chroma(uploaded_file)
            st.session_state.doc_text = text
            if "doc_recorded" not in st.session_state or st.session_state.doc_recorded != uploaded_file.name:
                record_document_upload(username)
                st.session_state.doc_recorded = uploaded_file.name
            st.success(f"✅ {uploaded_file.name} ({num_chunks} chunks)")

    if not st.session_state.doc_text:
        if st.button("📘 Try Sample: Biology Notes", use_container_width=True):
            with st.spinner("Loading sample document..."):
                with open("sample_data/sample_biology_notes.txt", "r") as f:
                    sample_text = f.read()
                num_chunks = load_text_into_chroma(sample_text)
                st.session_state.doc_text = sample_text
                if "doc_recorded" not in st.session_state or st.session_state.doc_recorded != "sample_biology_notes":
                    record_document_upload(username)
                    st.session_state.doc_recorded = "sample_biology_notes"
                st.rerun()

    if st.session_state.doc_text:
        words = len(st.session_state.doc_text.split())
        st.caption(f"{words:,} words · {len(st.session_state.doc_text):,} characters")

        if st.button("🗑 Remove Document", use_container_width=True):
            st.session_state.doc_text = ""
            st.session_state.chat_history = []
            st.session_state.flashcards = []
            st.session_state.quiz = []
            st.rerun()

    st.markdown("<div style='flex-grow: 1; min-height: 120px;'></div>", unsafe_allow_html=True)
    st.divider()
    authenticator.logout("Log Out", "sidebar")

# ── CHAT PAGE ────────────────────────────────────────────────────
if nav == "💬 Chat":
    if not st.session_state.doc_text and not st.session_state.chat_history:
        st.markdown("""
        <div class='empty-state'>
            <div class='empty-state-icon'>👋</div>
            <h3>Welcome to LearnMate AI</h3>
            <p>Upload your study material and I can help you:</p>
            <div class='empty-state-features'>
                <div>📄 Summarize notes</div>
                <div>💬 Answer questions</div>
                <div>📝 Create quizzes</div>
                <div>🧠 Find weak areas</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # display chat history
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    # chat input
    user_input = st.chat_input("Ask a question about your document.")

    if user_input:
        with st.chat_message("user"):
            st.write(user_input)
        st.session_state.chat_history.append({"role": "user", "content": user_input})

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                context = search_relevant_chunks(user_input)
                reply = ask_ai(user_input, context, st.session_state.chat_history)
            st.write(reply)
        st.session_state.chat_history.append({"role": "assistant", "content": reply})

# ── FLASHCARDS PAGE ───────────────────────────────────────────────
elif nav == "🃏 Flashcards":
    if not st.session_state.doc_text:
        st.markdown("""
        <div class='empty-state'>
            <div class='empty-state-icon'>🃏</div>
            <h3>No flashcards yet</h3>
            <p>Upload a document and I'll turn it into bite-sized<br>flashcards to help you memorize key concepts.</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        if st.button("✨ Generate Flashcards", use_container_width=True):
            with st.spinner("Creating flashcards..."):
                try:
                    st.session_state.flashcards = generate_flashcards(st.session_state.doc_text)
                    st.session_state.card_index = 0
                    st.session_state.card_flipped = False
                except Exception as e:
                    st.error(f"Error generating flashcards: {e}")

        if st.session_state.flashcards:
            cards = st.session_state.flashcards
            idx = st.session_state.card_index
            flipped = st.session_state.card_flipped
            card = cards[idx]

            st.divider()
            st.caption(f"Card {idx+1} of {len(cards)}")
            st.progress((idx+1) / len(cards))

            st.markdown(f"""
            <div style="
                background: #1e1e2e;
                border: 1px solid #6C63FF;
                border-radius: 16px;
                padding: 40px;
                text-align: center;
                min-height: 180px;
                margin: 20px 0;
            ">
                <p style="color: #888; font-size: 12px; letter-spacing: 1px; text-transform: uppercase;">
                    {'ANSWER' if flipped else 'QUESTION — click Flip to reveal'}
                </p>
                <p style="color: white; font-size: 20px; margin-top: 16px;">
                    {card['back'] if flipped else card['front']}
                </p>
            </div>
            """, unsafe_allow_html=True)

            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("← Previous", use_container_width=True, disabled=idx == 0):
                    st.session_state.card_index -= 1
                    st.session_state.card_flipped = False
                    st.rerun()
            with col2:
                if st.button("🔄 Flip", use_container_width=True):
                    st.session_state.card_flipped = not flipped
                    st.rerun()
            with col3:
                if st.button("Next →", use_container_width=True, disabled=idx == len(cards) - 1):
                    st.session_state.card_index += 1
                    st.session_state.card_flipped = False
                    st.rerun()

# ── QUIZ PAGE ──────────────────────────────────────────────────────
elif nav == "🧠 Quiz":
    if not st.session_state.doc_text:
        st.markdown("""
        <div class='empty-state'>
            <div class='empty-state-icon'>🧠</div>
            <h3>No quiz yet</h3>
            <p>Upload a document and test yourself with<br>AI-generated questions tailored to your material.</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        col1, col2 = st.columns(2)
        with col1:
            difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"])
        with col2:
            q_type = st.selectbox("Question Type", ["MCQ", "True/False", "Short Answer"])

        if st.button("🎯 Generate Quiz", use_container_width=True):
            with st.spinner("Building Quiz..."):
                try:
                    st.session_state.quiz = generate_quiz(st.session_state.doc_text, difficulty, q_type)
                    st.session_state.quiz_answers = {}
                    st.session_state.quiz_submitted = False
                except Exception as e:
                    st.error(f"Error generating quiz: {e}")

        if st.session_state.quiz:
            st.divider()

            for i, q in enumerate(st.session_state.quiz):
                st.markdown(f"**Q{i+1}. {q['question']}**")

                if q.get("type") == "short":
                    answer = st.text_input(f"Your answer:", key=f"quiz_q_{i}", disabled=st.session_state.quiz_submitted)
                    if answer:
                        st.session_state.quiz_answers[i] = answer
                else:
                    selected = st.radio(
                        label=f"q_{i}",
                        options=q["options"],
                        index=None,
                        key=f"quiz_q_{i}",
                        label_visibility="collapsed",
                        disabled=st.session_state.quiz_submitted
                    )
                    if selected:
                        st.session_state.quiz_answers[i] = selected

                if st.session_state.quiz_submitted:
                    user_ans = st.session_state.quiz_answers.get(i, "")
                    if q.get("type") == "short":
                        is_correct = st.session_state.get(f"short_correct_{i}", False)
                    else:
                        is_correct = user_ans.startswith(q["answer"][0]) if user_ans else False

                    if is_correct:
                        st.success("✅ Correct!")
                    else:
                        st.error(f"❌ Wrong — correct answer: {q['answer']}")
                st.divider()

            if not st.session_state.quiz_submitted:
                answered = len(st.session_state.quiz_answers)
                total = len(st.session_state.quiz)
                if st.button(f"Submit Answers ({answered}/{total} answered)", use_container_width=True):
                    score = 0
                    for i, q in enumerate(st.session_state.quiz):
                        user_ans = st.session_state.quiz_answers.get(i, "")
                        if q.get("type") == "short":
                            correct = check_short_answer(q["question"], q["answer"], user_ans)
                            st.session_state[f"short_correct_{i}"] = correct
                            if correct:
                                score += 1
                        else:
                            if user_ans.startswith(q["answer"][0]):
                                score += 1
                    record_quiz_result(username, score, total)
                    st.session_state.quiz_submitted = True
                    st.rerun()
            else:
                score = sum(
                    1 for i, q in enumerate(st.session_state.quiz)
                    if (st.session_state.get(f"short_correct_{i}", False) if q.get("type") == "short"
                        else st.session_state.quiz_answers.get(i, "").startswith(q["answer"][0]))
                )
                total = len(st.session_state.quiz)
                st.metric("Your Score", f"{score} / {total}")
                if st.button("🔄 Try Again", use_container_width=True):
                    st.session_state.quiz_answers = {}
                    st.session_state.quiz_submitted = False
                    st.rerun()

# ── DASHBOARD PAGE ──────────────────────────────────────────────────
elif nav == "📊 Dashboard":
    st.subheader("📊 Your Study Progress")

    progress = load_progress(username)
    accuracy = get_accuracy(username)
    weak_topics = get_weak_topics(username)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("🔥 Current Streak", f"{progress['current_streak']} days")
    with col2:
        st.metric("📚 Documents Studied", progress["documents_uploaded"])
    with col3:
        st.metric("📝 Quizzes Taken", progress["quizzes_taken"])
    with col4:
        st.metric("⭐ Overall Accuracy", f"{accuracy}%")

    st.divider()
    st.caption("Accuracy Progress")
    st.progress(accuracy / 100)
    st.divider()

    st.subheader("🎯 Areas to Improve")
    if weak_topics:
        for topic in weak_topics:
            st.markdown(f"- ⚠️ **{topic}**")
        st.info("💡 Tip: Revisit these topics in Chat or generate new flashcards on them!")
    else:
        if progress["quizzes_taken"] == 0:
            st.info("Take a few quizzes to see your weak topics here!")
        else:
            st.success("🎉 No weak topics yet — great job!")

    st.divider()
    st.subheader("📈 Question Stats")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Total Questions Answered", progress["total_questions"])
    with col2:
        st.metric("Correct Answers", progress["correct_answers"])

    st.divider()
    if st.button("🗑 Reset My Progress"):
        if os.path.exists("progress.json"):
            os.remove("progress.json")
        st.success("Progress reset!")
        st.rerun()