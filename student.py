from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from auth import login_required, role_required
from utils import (
    LAB_TYPES,
    add_activity,
    average_quiz_score,
    completion_percent,
    current_user,
    get_lesson,
    get_lessons,
    get_quiz_for_lesson,
    mark_lesson_complete,
    new_id,
    now_iso,
    read_json,
    student_completed_lessons,
    student_contest_submissions,
    student_lab_submissions,
    student_quiz_results,
    summarize_student,
    write_json,
)


student_bp = Blueprint("student", __name__)


def student_context():
    user = current_user()
    return {"user": user, "summary": summarize_student(user) if user else None}


@student_bp.route("/dashboard")
@login_required
@role_required("student")
def dashboard():
    user = current_user()
    grade = user.get("grade")
    lessons = get_lessons(grade)
    completed = student_completed_lessons(user["id"])
    activities = [
        item for item in read_json("progress.json").get("activities", [])
        if item.get("student_id") == user["id"]
    ][:8]
    recommended = [lesson for lesson in lessons if lesson["id"] not in completed][:3]
    students = [summarize_student(item) for item in read_json("users.json").get("users", []) if item.get("role") == "student"]
    leaderboard = sorted(students, key=lambda item: (item.get("points", 0), item.get("contest_score", 0)), reverse=True)[:5]
    stats = {
        "completed": len(completed),
        "total_lessons": len(lessons),
        "quiz_done": len(student_quiz_results(user["id"])),
        "labs": len(student_lab_submissions(user["id"])),
        "contest_score": sum(item.get("points", 0) for item in student_contest_submissions(user["id"]) if item.get("result") == "AC"),
        "completion": completion_percent(user["id"], grade),
        "quiz_average": average_quiz_score(user["id"]),
    }
    return render_template("student/dashboard.html", **student_context(), stats=stats, activities=activities, recommended=recommended, leaderboard=leaderboard)


@student_bp.route("/lessons")
@login_required
@role_required("student")
def lessons():
    user = current_user()
    grade = request.args.get("grade", user.get("grade", "6"))
    lessons_list = get_lessons(grade)
    completed = student_completed_lessons(user["id"])
    topics = {}
    for lesson in lessons_list:
        topics.setdefault(lesson["topic"], []).append(lesson)
    return render_template("student/lessons.html", **student_context(), grade=grade, topics=topics, completed=completed)


@student_bp.route("/lesson/<lesson_id>", methods=["GET", "POST"])
@login_required
@role_required("student")
def lesson_detail(lesson_id):
    lesson = get_lesson(lesson_id)
    if not lesson:
        flash("Không tìm thấy bài học.", "danger")
        return redirect(url_for("student.lessons"))
    if request.method == "POST":
        mark_lesson_complete(session["user_id"], lesson_id)
        flash("Đã ghi nhận hoàn thành bài học.", "success")
        return redirect(url_for("student.quiz", lesson_id=lesson_id))

    lessons_in_grade = get_lessons(lesson.get("grade"))
    index = lessons_in_grade.index(lesson)
    previous_lesson = lessons_in_grade[index - 1] if index > 0 else None
    next_lesson = lessons_in_grade[index + 1] if index + 1 < len(lessons_in_grade) else None
    completed = lesson_id in student_completed_lessons(session["user_id"])
    return render_template("student/lesson_detail.html", **student_context(), lesson=lesson, quiz=get_quiz_for_lesson(lesson_id), previous_lesson=previous_lesson, next_lesson=next_lesson, completed=completed)


@student_bp.route("/quiz/<lesson_id>", methods=["GET", "POST"])
@login_required
@role_required("student")
def quiz(lesson_id):
    lesson = get_lesson(lesson_id)
    quiz_data = get_quiz_for_lesson(lesson_id)
    if not lesson or not quiz_data:
        flash("Bài học này chưa có trắc nghiệm.", "warning")
        return redirect(url_for("student.lesson_detail", lesson_id=lesson_id))

    if request.method == "POST":
        questions = quiz_data.get("questions", [])
        score = 0
        answers = {}
        for question in questions:
            selected = request.form.get(question["id"])
            answers[question["id"]] = selected
            if selected == question.get("answer"):
                score += 1

        progress = read_json("progress.json")
        result = {
            "id": new_id("qr_"),
            "student_id": session["user_id"],
            "lesson_id": lesson_id,
            "quiz_id": quiz_data["id"],
            "score": score,
            "total": len(questions),
            "answers": answers,
            "created_at": now_iso(),
        }
        progress.setdefault("quiz_results", []).append(result)
        write_json("progress.json", progress)
        add_activity(session["user_id"], f"Làm trắc nghiệm {lesson['title']}: {score}/{len(questions)}", "fa-circle-check")
        return render_template("student/quiz_result.html", **student_context(), lesson=lesson, quiz=quiz_data, result=result)

    return render_template("student/quiz.html", **student_context(), lesson=lesson, quiz=quiz_data)


@student_bp.route("/documents")
@login_required
@role_required("student")
def documents():
    grade = request.args.get("grade", "")
    doc_type = request.args.get("type", "")
    query = request.args.get("q", "").lower()
    docs = read_json("documents.json").get("documents", [])
    if grade:
        docs = [doc for doc in docs if grade in doc.get("grades", [doc.get("grade")])]
    if doc_type:
        docs = [doc for doc in docs if doc.get("type") == doc_type]
    if query:
        docs = [doc for doc in docs if query in doc.get("title", "").lower() or query in doc.get("description", "").lower()]
    return render_template("student/documents.html", **student_context(), documents=docs, filters={"grade": grade, "type": doc_type, "q": query})


@student_bp.route("/documents/<document_id>")
@login_required
@role_required("student")
def document_detail(document_id):
    documents_data = read_json("documents.json").get("documents", [])
    document = next((doc for doc in documents_data if doc.get("id") == document_id), None)
    if not document:
        flash("Không tìm thấy tài liệu.", "danger")
        return redirect(url_for("student.documents"))
    return render_template("student/document_detail.html", **student_context(), document=document)


@student_bp.route("/lab")
@login_required
@role_required("student")
def lab():
    user = current_user()
    assignments = [
        item for item in read_json("lab_assignments.json").get("assignments", [])
        if user.get("grade") in item.get("grades", [])
    ]
    submissions = student_lab_submissions(user["id"])
    return render_template("student/lab.html", **student_context(), lab_types=LAB_TYPES, assignments=assignments, submissions=submissions)


def submit_lab(lab_type, payload):
    submissions_data = read_json("lab_submissions.json")
    submissions_data.setdefault("submissions", []).append({
        "id": new_id("ls_"),
        "student_id": session["user_id"],
        "lab_type": lab_type,
        "assignment_id": payload.get("assignment_id", ""),
        "exercise_id": payload.get("exercise_id", ""),
        "code": payload.get("code", ""),
        "html": payload.get("html", ""),
        "project_url": payload.get("project_url", ""),
        "screenshot_url": payload.get("screenshot_url", ""),
        "answer": payload.get("answer", ""),
        "submitted_at": now_iso(),
        "status": "submitted",
        "teacher_comment": "",
        "score": None,
    })
    write_json("lab_submissions.json", submissions_data)
    add_activity(session["user_id"], f"Đã nộp Lab {LAB_TYPES.get(lab_type, lab_type)}", "fa-flask")


@student_bp.route("/lab/<lab_type>", methods=["GET", "POST"])
@login_required
@role_required("student")
def lab_detail(lab_type):
    if lab_type not in LAB_TYPES:
        flash("Lab không tồn tại.", "danger")
        return redirect(url_for("student.lab"))
    user = current_user()
    assignments = [
        item for item in read_json("lab_assignments.json").get("assignments", [])
        if item.get("lab_type") == lab_type and user.get("grade") in item.get("grades", [])
    ]
    if request.method == "POST":
        submit_lab(lab_type, request.form)
        flash("Đã nộp bài Lab. Giáo viên sẽ chấm và phản hồi.", "success")
        return redirect(url_for("student.lab_detail", lab_type=lab_type))
    template = f"student/lab_{lab_type}.html" if lab_type in {"scratch", "python", "html"} else "student/lab_info.html"
    return render_template(template, **student_context(), lab_type=lab_type, lab_name=LAB_TYPES[lab_type], assignments=assignments, submissions=student_lab_submissions(user["id"]))


@student_bp.route("/contest")
@login_required
@role_required("student")
def contest():
    difficulty = request.args.get("difficulty", "")
    query = request.args.get("q", "").lower()
    problems = read_json("contest_problems.json").get("problems", [])
    if difficulty:
        problems = [problem for problem in problems if problem.get("difficulty") == difficulty]
    if query:
        problems = [problem for problem in problems if query in problem.get("title", "").lower()]
    submissions = student_contest_submissions(session["user_id"])
    solved = {item.get("problem_id") for item in submissions if item.get("result") == "AC"}
    students = [summarize_student(item) for item in read_json("users.json").get("users", []) if item.get("role") == "student"]
    leaderboard = sorted(students, key=lambda item: item.get("contest_score", 0), reverse=True)[:10]
    return render_template("student/contest.html", **student_context(), problems=problems, solved=solved, leaderboard=leaderboard)


@student_bp.route("/contest/<problem_id>", methods=["GET", "POST"])
@login_required
@role_required("student")
def contest_detail(problem_id):
    problems = read_json("contest_problems.json").get("problems", [])
    problem = next((item for item in problems if item.get("id") == problem_id), None)
    if not problem:
        flash("Không tìm thấy bài thi đấu.", "danger")
        return redirect(url_for("student.contest"))

    judge = None
    if request.method == "POST":
        code = request.form.get("code", "")
        language = request.form.get("language", "python")
        expected = problem.get("examples", [{}])[0].get("output", "").strip()
        sample_output = request.form.get("sample_output", "").strip()
        result = "AC" if sample_output == expected else "WA"
        points = problem.get("points", 0) if result == "AC" else 0
        submissions_data = read_json("contest_submissions.json")
        submissions_data.setdefault("submissions", []).append({
            "id": new_id("cs_"),
            "student_id": session["user_id"],
            "problem_id": problem_id,
            "language": language,
            "code": code,
            "result": result,
            "points": points,
            "submitted_at": now_iso(),
        })
        write_json("contest_submissions.json", submissions_data)
        judge = {"result": result, "points": points, "expected": expected, "sample_output": sample_output}
        add_activity(session["user_id"], f"Nộp bài thi đấu {problem['title']}: {result}", "fa-trophy")

    history = [item for item in student_contest_submissions(session["user_id"]) if item.get("problem_id") == problem_id]
    return render_template("student/contest_detail.html", **student_context(), problem=problem, history=history, judge=judge)


@student_bp.route("/career")
@login_required
@role_required("student")
def career():
    data = read_json("career_quiz.json")
    return render_template("student/career.html", **student_context(), careers=data.get("careers", []))


@student_bp.route("/career/quiz", methods=["GET", "POST"])
@login_required
@role_required("student")
def career_quiz():
    data = read_json("career_quiz.json")
    result = None
    top_results = []
    if request.method == "POST":
        careers = {career.get("key"): career for career in data.get("careers", [])}
        scores = {key: 0 for key in careers}
        for question in data.get("questions", []):
            career_key = request.form.get(question["id"])
            if career_key:
                scores[career_key] = scores.get(career_key, 0) + 1
        total = max(sum(scores.values()), 1)
        top_results = []
        for key, score in sorted(scores.items(), key=lambda item: item[1], reverse=True)[:5]:
            career = careers.get(key)
            if career:
                top_results.append({
                    "career": career,
                    "score": score,
                    "percent": round(score / total * 100),
                })
        top_key = max(scores, key=scores.get) if scores else "software"
        result = careers.get(top_key)
        add_activity(session["user_id"], "Hoàn thành trắc nghiệm hướng nghiệp CNTT", "fa-compass")
    return render_template("student/career_quiz.html", **student_context(), questions=data.get("questions", []), careers=data.get("careers", []), result=result, top_results=top_results)


@student_bp.route("/profile", methods=["GET", "POST"])
@login_required
@role_required("student")
def profile():
    if request.method == "POST":
        users_data = read_json("users.json")
        for user in users_data.get("users", []):
            if user.get("id") == session["user_id"]:
                user["name"] = request.form.get("name", user.get("name"))
                user["class_name"] = request.form.get("class_name", user.get("class_name"))
                user["avatar_color"] = request.form.get("avatar_color", user.get("avatar_color"))
                session["name"] = user["name"]
                break
        write_json("users.json", users_data)
        flash("Hồ sơ đã được cập nhật.", "success")
        return redirect(url_for("student.profile"))

    user = current_user()
    chart = {
        "completed": completion_percent(user["id"], user.get("grade")),
        "quiz": average_quiz_score(user["id"]),
        "labs": len(student_lab_submissions(user["id"])),
    }
    activities = [item for item in read_json("progress.json").get("activities", []) if item.get("student_id") == user["id"]][:10]
    return render_template("student/profile.html", **student_context(), chart=chart, activities=activities)
