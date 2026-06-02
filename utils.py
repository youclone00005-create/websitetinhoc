import json
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from flask import session


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

DATA_FILES = {
    "users.json": {"users": []},
    "lessons.json": {"lessons": []},
    "quizzes.json": {"quizzes": []},
    "progress.json": {"lesson_progress": [], "quiz_results": [], "activities": []},
    "documents.json": {"documents": []},
    "lab_assignments.json": {"assignments": []},
    "lab_submissions.json": {"submissions": []},
    "contest_problems.json": {"problems": []},
    "contest_submissions.json": {"submissions": []},
    "career_quiz.json": {"questions": [], "careers": []},
    "game_questions.json": {"millionaire": []},
    "virus_maps.json": {"tech_clues": []},
    "game_scores.json": {"scores": []},
    "game_leaderboard.json": {"millionaire": [], "virus": [], "overall": []},
}

GRADE_ACCENTS = {
    "6": "cyan",
    "7": "green",
    "8": "orange",
    "9": "purple",
}

LAB_TYPES = {
    "basic": "Máy tính cơ bản",
    "internet": "Internet",
    "scratch": "Scratch",
    "python": "Python",
    "html": "HTML",
}


def ensure_data_files():
    DATA_DIR.mkdir(exist_ok=True)
    for filename, default in DATA_FILES.items():
        path = DATA_DIR / filename
        if not path.exists():
            write_json(filename, default)


def read_json(filename):
    ensure_data_files()
    path = DATA_DIR / filename
    if not path.exists():
        return DATA_FILES.get(filename, {})
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def write_json(filename, data):
    DATA_DIR.mkdir(exist_ok=True)
    path = DATA_DIR / filename
    with path.open("w", encoding="utf-8", newline="\n") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)


def now_iso():
    return datetime.now().replace(microsecond=0).isoformat()


def today_text():
    return datetime.now().strftime("%Y-%m-%d")


def new_id(prefix):
    return f"{prefix}{uuid4().hex[:8]}"


def current_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    return get_user(user_id)


def get_user(user_id):
    users = read_json("users.json").get("users", [])
    return next((user for user in users if user.get("id") == user_id), None)


def get_students():
    return [user for user in read_json("users.json").get("users", []) if user.get("role") == "student"]


def get_teachers():
    return [user for user in read_json("users.json").get("users", []) if user.get("role") == "teacher"]


def get_lessons(grade=None):
    lessons = read_json("lessons.json").get("lessons", [])
    if grade:
        lessons = [lesson for lesson in lessons if lesson.get("grade") == str(grade)]
    return sorted(lessons, key=lambda item: (item.get("grade", ""), item.get("order", 0), item.get("title", "")))


def get_lesson(lesson_id):
    return next((lesson for lesson in get_lessons() if lesson.get("id") == lesson_id), None)


def get_quiz_for_lesson(lesson_id):
    quizzes = read_json("quizzes.json").get("quizzes", [])
    return next((quiz for quiz in quizzes if quiz.get("lesson_id") == lesson_id), None)


def add_activity(student_id, text, icon="fa-bolt"):
    progress = read_json("progress.json")
    progress.setdefault("activities", []).insert(0, {
        "id": new_id("act_"),
        "student_id": student_id,
        "text": text,
        "icon": icon,
        "created_at": now_iso(),
    })
    progress["activities"] = progress["activities"][:100]
    write_json("progress.json", progress)


def mark_lesson_complete(student_id, lesson_id):
    progress = read_json("progress.json")
    items = progress.setdefault("lesson_progress", [])
    if not any(item.get("student_id") == student_id and item.get("lesson_id") == lesson_id for item in items):
        items.append({"student_id": student_id, "lesson_id": lesson_id, "completed_at": now_iso()})
        lesson = get_lesson(lesson_id)
        if lesson:
            add_activity(student_id, f"Đã hoàn thành bài: {lesson['title']}", "fa-book-open")
    write_json("progress.json", progress)


def student_completed_lessons(student_id):
    progress = read_json("progress.json")
    return {
        item.get("lesson_id")
        for item in progress.get("lesson_progress", [])
        if item.get("student_id") == student_id
    }


def student_quiz_results(student_id):
    progress = read_json("progress.json")
    return [
        result for result in progress.get("quiz_results", [])
        if result.get("student_id") == student_id
    ]


def student_lab_submissions(student_id):
    return [
        item for item in read_json("lab_submissions.json").get("submissions", [])
        if item.get("student_id") == student_id
    ]


def student_contest_submissions(student_id):
    return [
        item for item in read_json("contest_submissions.json").get("submissions", [])
        if item.get("student_id") == student_id
    ]


def completion_percent(student_id, grade=None):
    lessons = get_lessons(grade)
    if not lessons:
        return 0
    completed = student_completed_lessons(student_id)
    return round(len([lesson for lesson in lessons if lesson.get("id") in completed]) / len(lessons) * 100)


def average_quiz_score(student_id):
    results = student_quiz_results(student_id)
    if not results:
        return 0
    percentages = [
        (result.get("score", 0) / max(result.get("total", 1), 1)) * 100
        for result in results
    ]
    return round(sum(percentages) / len(percentages), 1)


def summarize_student(student):
    student_id = student.get("id")
    return {
        **student,
        "completion": completion_percent(student_id, student.get("grade")),
        "quiz_average": average_quiz_score(student_id),
        "lab_count": len(student_lab_submissions(student_id)),
        "contest_score": sum(item.get("points", 0) for item in student_contest_submissions(student_id) if item.get("result") == "AC"),
    }


def teacher_dashboard_stats():
    students = get_students()
    lab_submissions = read_json("lab_submissions.json").get("submissions", [])
    return {
        "student_count": len(students),
        "pending_labs": len([item for item in lab_submissions if item.get("status") != "graded"]),
        "lesson_count": len(read_json("lessons.json").get("lessons", [])),
        "document_count": len(read_json("documents.json").get("documents", [])),
    }


def class_completion_series():
    students = get_students()
    series = []
    for grade in ["6", "7", "8", "9"]:
        grade_students = [student for student in students if student.get("grade") == grade]
        if not grade_students:
            series.append(0)
            continue
        series.append(round(sum(completion_percent(student["id"], grade) for student in grade_students) / len(grade_students), 1))
    return series


def quiz_week_series():
    results = read_json("progress.json").get("quiz_results", [])
    values = [0, 0, 0, 0]
    counts = [0, 0, 0, 0]
    for index, result in enumerate(results[-20:]):
        bucket = min(index // 5, 3)
        values[bucket] += (result.get("score", 0) / max(result.get("total", 1), 1)) * 10
        counts[bucket] += 1
    return [round(values[index] / counts[index], 1) if counts[index] else 0 for index in range(4)]


def add_xp_to_user(user_id, xp_amount):
    if xp_amount <= 0:
        return
    users_data = read_json("users.json")
    for user in users_data.get("users", []):
        if user.get("id") == user_id:
            user["points"] = user.get("points", 0) + xp_amount
            check_and_award_badges(user)
            break
    write_json("users.json", users_data)
    update_overall_game_leaderboard()


def check_and_award_badges(user):
    scores = read_json("game_scores.json").get("scores", [])
    user_id = user.get("id")
    badges = user.setdefault("badges", [])
    user_scores = [score for score in scores if score.get("user_id") == user_id]
    millionaire_scores = [score for score in user_scores if score.get("game") == "millionaire"]
    virus_wins = [score for score in user_scores if score.get("game") == "virus" and score.get("won")]

    awards = []
    if user_scores:
        awards.append("first_game")
    if any(score.get("score", 0) >= 1_000_000 for score in millionaire_scores):
        awards.append("millionaire")
    if any(score.get("score", 0) >= 10_000_000 for score in millionaire_scores):
        awards.append("billionaire")
    if virus_wins:
        awards.append("virus_hunter")
    if len([score for score in virus_wins if score.get("difficulty") == "hard"]) >= 3:
        awards.append("virus_master")
    if len(user_scores) >= 50:
        awards.append("game_addict")
    if any(score.get("game") == "millionaire" and score.get("won") and not score.get("used_lifelines") for score in user_scores):
        awards.append("no_lifeline")
    if any(score.get("game") == "virus" and score.get("difficulty") == "medium" and score.get("won") and score.get("elapsed_s", 9999) < 60 for score in user_scores):
        awards.append("speed_hunter")

    for award in awards:
        if award not in badges:
            badges.append(award)


def update_leaderboard(game, user_id, user_name, value):
    leaderboard = read_json("game_leaderboard.json")
    rows = leaderboard.setdefault(game, [])
    existing = next((row for row in rows if row.get("user_id") == user_id), None)
    if existing:
        if game == "millionaire":
            existing["score"] = max(existing.get("score", 0), value)
        else:
            existing["wins"] = existing.get("wins", 0) + value
        existing["user_name"] = user_name
        existing["updated_at"] = now_iso()
    else:
        rows.append({
            "user_id": user_id,
            "user_name": user_name,
            "score": value if game == "millionaire" else 0,
            "wins": value if game == "virus" else 0,
            "updated_at": now_iso(),
        })
    if game == "millionaire":
        leaderboard[game] = sorted(rows, key=lambda row: row.get("score", 0), reverse=True)[:50]
    else:
        leaderboard[game] = sorted(rows, key=lambda row: row.get("wins", 0), reverse=True)[:50]
    write_json("game_leaderboard.json", leaderboard)
    update_overall_game_leaderboard()


def update_overall_game_leaderboard():
    leaderboard = read_json("game_leaderboard.json")
    users = [
        user for user in read_json("users.json").get("users", [])
        if user.get("role") == "student"
    ]
    leaderboard["overall"] = sorted([
        {
            "user_id": user.get("id"),
            "user_name": user.get("name"),
            "points": user.get("points", 0),
        }
        for user in users
    ], key=lambda row: row.get("points", 0), reverse=True)[:50]
    write_json("game_leaderboard.json", leaderboard)
