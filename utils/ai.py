from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()
client = OpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1"
)

def ask_ai(question, context="", chat_history=[]):
    system_prompt = "You are a helpful study assistant. Answer clearly and concisely. Remember previous messages in the conversation."

    if context:
        system_prompt += f"\n\nUse ONLY this context to answer:\n{context}"

    # Build messages with history
    messages = [{"role": "system", "content": system_prompt}]

    # Add last 6 messages for memory (3 exchanges)
    for msg in chat_history[-6:]:
        messages.append({"role": msg["role"], "content": msg["content"]})

    # Add current question
    messages.append({"role": "user", "content": question})

    response = client.chat.completions.create(
        model="google/gemma-4-31b-it:free",
        messages=messages
    )
    return response.choices[0].message.content

def generate_flashcards(context):
    prompt = """Create 6 flashcards from this material.
Return ONLY a python list of dicts like:
[{"front": "Question?", "back": "Answer."}]
No markdown, no extra text."""

    response = client.chat.completions.create(
        model="google/gemma-4-31b-it:free",
        messages=[
            {"role": "user", "content": prompt + "\n\n" + context[:10000]}       
        ]
    )
    import ast
    import json

    raw = response.choices[0].message.content.strip()
    raw = raw.replace("```python", "").replace("```json", "").replace("```", "").strip()

    try:
        return ast.literal_eval(raw)
    except Exception:
        try:
            return json.loads(raw)
        except Exception:
            return []   

def generate_quiz(context, difficulty="Medium", q_type="MCQ"):
    if q_type == "MCQ":
        format_instructions = """Return ONLY a Python list of dicts like:
[{"question": "...", "options": ["A) ...", "B) ...", "C) ...", "D) ..."], "answer": "A) ...", "type": "mcq"}]
The answer must be the FULL option string, e.g. "A) Hexadecimal"."""
    elif q_type == "True/False":
        format_instructions = """Return ONLY a Python list of dicts like:
[{"question": "...", "options": ["True", "False"], "answer": "True", "type": "tf"}]"""
    else:  # Short answer
        format_instructions = """Return ONLY a Python list of dicts like:
[{"question": "...", "answer": "expected short answer", "type": "short"}]"""

    prompt = f"""Create 5 {difficulty.lower()}-difficulty questions from this material.
{format_instructions}
No markdown, no extra text."""

    response = client.chat.completions.create(
        model="google/gemma-4-31b-it:free",
        messages=[
            {"role": "user", "content": prompt + "\n\n" + context[:10000]}
        ]
    )

    import ast
    import json

    raw = response.choices[0].message.content.strip()
    raw = raw.replace("```python", "").replace("```json", "").replace("```", "").strip()

    try:
        return ast.literal_eval(raw)
    except Exception:
        try:
            return json.loads(raw)
        except Exception:
            return []

def check_short_answer(question, correct_answer, user_answer):
    """Use AI to grade short answer questions."""
    prompt = f"""Question: {question}
Expected answer: {correct_answer}
Student's answer: {user_answer}

Is the student's answer correct or close enough in meaning? Reply with ONLY "CORRECT" or "INCORRECT"."""

    response = client.chat.completions.create(
        model="google/gemma-4-31b-it:free",
        messages=[{"role": "user", "content": prompt}]
    )
    result = response.choices[0].message.content.strip().upper()
    return "CORRECT" in result
 