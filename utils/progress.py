import json
import os
from datetime import date, timedelta

def get_progress_file(username):
    os.makedirs("user_data", exist_ok=True)
    return f"user_data/{username}_progress.json"

def load_progress(username):
    path = get_progress_file(username)
    if os.path.exists(path):
        with open(path, "r") as f:
            data = json.load(f)
            # backward compatibility for users created before streaks existed
            if "current_streak" not in data:
                data["current_streak"] = 0
            if "longest_streak" not in data:
                data["longest_streak"] = 0
            if "last_active_date" not in data:
                data["last_active_date"] = None
            return data
    return {
        "documents_uploaded": 0,
        "quizzes_taken": 0,
        "total_questions": 0,
        "correct_answers": 0,
        "weak_topics": {},
        "current_streak": 0,
        "longest_streak": 0,
        "last_active_date": None
    }

def update_streak(username):
    """Call this once per session/day the user is active"""
    data = load_progress(username)
    today = date . today().isoformat()
    last_active = data.get("last_active_date")

    if last_active == today:
        #already counted today, do nothing
        pass
    elif last_active == (date.today() - timedelta(days = 1)).isoformat():
        #active yesterday streak continues.
        data["current_streak"] += 1
    elif last_active is None:
        # first time ever
        data["current_streak"] = 1
    else:
        #Strea broken missed a day or two.
        data["current_streak"] = 1
    data["last_active_date"] = today
    data["longest_streak"] = max(data["longest_streak"], data["current_streak"])

    save_progress(username,data)
    return data["current_streak"]

def save_progress(username, data):
    path = get_progress_file(username)
    with open(path, "w") as f:
        json.dump(data, f, indent=2)

def record_document_upload(username):
    data = load_progress(username)
    data["documents_uploaded"] += 1
    save_progress(username, data)

def record_quiz_result(username, score, total, topic="General"):
    data = load_progress(username)
    data["quizzes_taken"] += 1
    data["total_questions"] += total
    data["correct_answers"] += score

    accuracy = score / total if total > 0 else 0
    if accuracy < 0.6:
        data["weak_topics"][topic] = data["weak_topics"].get(topic, 0) + 1

    save_progress(username, data)

def get_accuracy(username):
    data = load_progress(username)
    if data["total_questions"] == 0:
        return 0
    return round((data["correct_answers"] / data["total_questions"]) * 100, 1)

def get_weak_topics(username):
    data = load_progress(username)
    sorted_topics = sorted(data["weak_topics"].items(), key=lambda x: -x[1])
    return [topic for topic, count in sorted_topics[:5]]
  

