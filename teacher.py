from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from auth import login_required, role_required
from utils import (
    LAB_TYPES,
    average_quiz_score,
    class_completion_series,
    completion_percent,
    current_user,
    get_lesson,
    get_lessons,
    get_students,
    new_id,
    now_iso,
    quiz_week_series,
    read_json,
    student_contest_submissions,
    student_lab_submissions,
    student_quiz_results,
    summarize_student,
    teacher_dashboard_stats,
    write_json,
)


teacher_bp = Blueprint("teacher", __name__)


def teacher_context():
    return {"user": current_user()}


def selected_grades(form):
    return form.getlist("grades") or [form.get("grade", "6")]


@teacher_bp.route("/dashboard")
@login_required
@role_required("teacher")
def dashboard():
    students = [summarize_student(student) for student in get_students()]
    grade_filter = request.args.get("grade", "")
    if grade_filter:
        students = [student for student in students if student.get("grade") == grade_filter]
    pending_labs = [
        item for item in read_json("lab_submissions.json").get("submissions", [])
        if item.get("status") != "graded"
    ][:5]
    return render_template(
        "teacher/dashboard.html",
        **teacher_context(),
        stats=teacher_dashboard_stats(),
        students=students[:10],
        pending_labs=pending_labs,
        class_completion=class_completion_series(),
        quiz_weeks=quiz_week_series(),
    )


@teacher_bp.route("/lessons", methods=["GET", "POST"])
@login_required
@role_required("teacher")
def lessons():
    lessons_data = read_json("lessons.json")
    quizzes_data = read_json("quizzes.json")
    if request.method == "POST":
        action = request.form.get("action")
        lesson_id = request.form.get("lesson_id")
        if action == "delete":
            lessons_data["lessons"] = [lesson for lesson in lessons_data.get("lessons", []) if lesson.get("id") != lesson_id]
            quizzes_data["quizzes"] = [quiz for quiz in quizzes_data.get("quizzes", []) if quiz.get("lesson_id") != lesson_id]
            flash("Đã xóa bài học và trắc nghiệm liên quan.", "success")
        else:
            payload = {
                "grade": request.form.get("grade", "6"),
                "topic": request.form.get("topic", "").strip(),
                "title": request.form.get("title", "").strip(),
                "theory": request.form.get("theory", "").strip(),
                "images": [url.strip() for url in request.form.get("images", "").splitlines() if url.strip()],
                "video_url": request.form.get("video_url", "").strip(),
                "order": int(request.form.get("order", 1) or 1),
                "updated_at": now_iso(),
            }
            if action == "update" and lesson_id:
                for lesson in lessons_data.get("lessons", []):
                    if lesson.get("id") == lesson_id:
                        lesson.update(payload)
                        break
                flash("Đã cập nhật bài học.", "success")
            else:
                quiz_id = new_id("q_")
                payload.update({"id": new_id("l_"), "quiz_id": quiz_id, "created_by": session["user_id"], "created_at": now_iso()})
                lessons_data.setdefault("lessons", []).append(payload)
                quizzes_data.setdefault("quizzes", []).append({"id": quiz_id, "lesson_id": payload["id"], "questions": []})
                flash("Đã thêm bài học mới.", "success")
        write_json("lessons.json", lessons_data)
        write_json("quizzes.json", quizzes_data)
        return redirect(url_for("teacher.lessons"))

    grade = request.args.get("grade")
    topic = request.args.get("topic", "")
    lessons_list = get_lessons(grade)
    if topic:
        lessons_list = [lesson for lesson in lessons_list if lesson.get("topic") == topic]
    topics = sorted({lesson.get("topic") for lesson in get_lessons() if lesson.get("topic")})
    return render_template("teacher/manage_lessons.html", **teacher_context(), lessons=lessons_list, topics=topics, edit_lesson=get_lesson(request.args.get("edit", "")))


@teacher_bp.route("/lessons/<lesson_id>/quiz", methods=["GET", "POST"])
@login_required
@role_required("teacher")
def manage_quiz(lesson_id):
    lesson = get_lesson(lesson_id)
    if not lesson:
        flash("Không tìm thấy bài học.", "danger")
        return redirect(url_for("teacher.lessons"))

    data = read_json("quizzes.json")
    quiz = next((item for item in data.get("quizzes", []) if item.get("lesson_id") == lesson_id), None)
    if not quiz:
        quiz = {"id": lesson.get("quiz_id") or new_id("q_"), "lesson_id": lesson_id, "questions": []}
        data.setdefault("quizzes", []).append(quiz)

    if request.method == "POST":
        action = request.form.get("action")
        question_id = request.form.get("question_id")
        if action == "delete":
            quiz["questions"] = [item for item in quiz.get("questions", []) if item.get("id") != question_id]
            flash("Đã xóa câu hỏi.", "success")
        else:
            question = {
                "id": question_id or new_id("qq_"),
                "question": request.form.get("question", "").strip(),
                "options": [
                    request.form.get("option_a", "").strip(),
                    request.form.get("option_b", "").strip(),
                    request.form.get("option_c", "").strip(),
                    request.form.get("option_d", "").strip(),
                ],
                "answer": request.form.get("answer", "A"),
                "explanation": request.form.get("explanation", "").strip(),
            }
            if action == "update":
                for index, item in enumerate(quiz.get("questions", [])):
                    if item.get("id") == question_id:
                        quiz["questions"][index] = question
                        break
            else:
                quiz.setdefault("questions", []).append(question)
            flash("Đã lưu câu hỏi trắc nghiệm.", "success")
        write_json("quizzes.json", data)
        return redirect(url_for("teacher.manage_quiz", lesson_id=lesson_id))

    return render_template("teacher/manage_quiz.html", **teacher_context(), lesson=lesson, quiz=quiz)


@teacher_bp.route("/documents", methods=["GET", "POST"])
@login_required
@role_required("teacher")
def documents():
    data = read_json("documents.json")
    if request.method == "POST":
        action = request.form.get("action")
        doc_id = request.form.get("document_id")
        if action == "delete":
            data["documents"] = [
                doc for doc in data.get("documents", [])
                if not (doc.get("id") == doc_id and doc.get("uploaded_by") == session["user_id"])
            ]
            flash("Đã xóa tài liệu của bạn.", "success")
        else:
            payload = {
                "title": request.form.get("title", "").strip(),
                "type": request.form.get("type", "pdf"),
                "url": request.form.get("url", "").strip(),
                "grades": selected_grades(request.form),
                "description": request.form.get("description", "").strip(),
                "uploaded_by": session["user_id"],
                "updated_at": now_iso(),
            }
            if action == "update" and doc_id:
                for doc in data.get("documents", []):
                    if doc.get("id") == doc_id and doc.get("uploaded_by") == session["user_id"]:
                        doc.update(payload)
                        break
                flash("Đã cập nhật tài liệu.", "success")
            else:
                payload.update({"id": new_id("d_"), "created_at": now_iso()})
                data.setdefault("documents", []).append(payload)
                flash("Đã thêm tài liệu.", "success")
        write_json("documents.json", data)
        return redirect(url_for("teacher.documents"))

    docs = data.get("documents", [])
    grade = request.args.get("grade", "")
    doc_type = request.args.get("type", "")
    if grade:
        docs = [doc for doc in docs if grade in doc.get("grades", [])]
    if doc_type:
        docs = [doc for doc in docs if doc.get("type") == doc_type]
    return render_template("teacher/manage_documents.html", **teacher_context(), documents=docs)


@teacher_bp.route("/documents/<document_id>")
@login_required
@role_required("teacher")
def document_detail(document_id):
    document = next((doc for doc in read_json("documents.json").get("documents", []) if doc.get("id") == document_id), None)
    if not document:
        flash("Không tìm thấy tài liệu.", "danger")
        return redirect(url_for("teacher.documents"))
    return render_template("teacher/document_detail.html", **teacher_context(), document=document)


@teacher_bp.route("/lab", methods=["GET", "POST"])
@login_required
@role_required("teacher")
def lab_assignments():
    data = read_json("lab_assignments.json")
    if request.method == "POST":
        action = request.form.get("action")
        assignment_id = request.form.get("assignment_id")
        if action == "delete":
            data["assignments"] = [item for item in data.get("assignments", []) if item.get("id") != assignment_id]
            flash("Đã xóa bài giao Lab.", "success")
        else:
            payload = {
                "teacher_id": session["user_id"],
                "lab_type": request.form.get("lab_type", "python"),
                "title": request.form.get("title", "").strip(),
                "description": request.form.get("description", "").strip(),
                "deadline": request.form.get("deadline", ""),
                "grades": selected_grades(request.form),
                "updated_at": now_iso(),
            }
            if action == "update" and assignment_id:
                for item in data.get("assignments", []):
                    if item.get("id") == assignment_id:
                        item.update(payload)
                        break
            else:
                payload.update({"id": new_id("la_"), "created_at": now_iso()})
                data.setdefault("assignments", []).append(payload)
            flash("Đã lưu bài giao Lab.", "success")
        write_json("lab_assignments.json", data)
        return redirect(url_for("teacher.lab_assignments"))

    return render_template("teacher/lab_assignments.html", **teacher_context(), assignments=data.get("assignments", []), lab_types=LAB_TYPES)


@teacher_bp.route("/grade_lab", methods=["GET", "POST"])
@login_required
@role_required("teacher")
def grade_lab():
    data = read_json("lab_submissions.json")
    if request.method == "POST":
        submission_id = request.form.get("submission_id")
        for submission in data.get("submissions", []):
            if submission.get("id") == submission_id:
                submission["score"] = float(request.form.get("score", 0) or 0)
                submission["teacher_comment"] = request.form.get("teacher_comment", "")
                submission["status"] = "graded"
                submission["graded_at"] = now_iso()
                submission["graded_by"] = session["user_id"]
                break
        write_json("lab_submissions.json", data)
        flash("Đã lưu đánh giá bài Lab.", "success")
        return redirect(url_for("teacher.grade_lab"))

    lab_type = request.args.get("lab_type", "")
    status = request.args.get("status", "")
    submissions = data.get("submissions", [])
    if lab_type:
        submissions = [item for item in submissions if item.get("lab_type") == lab_type]
    if status:
        submissions = [item for item in submissions if item.get("status") == status]
    students = {student["id"]: student for student in get_students()}
    assignments = {item["id"]: item for item in read_json("lab_assignments.json").get("assignments", [])}
    return render_template("teacher/grade_lab.html", **teacher_context(), submissions=submissions, students=students, assignments=assignments, lab_types=LAB_TYPES)


@teacher_bp.route("/contest", methods=["GET", "POST"])
@login_required
@role_required("teacher")
def contest():
    data = read_json("contest_problems.json")
    if request.method == "POST":
        action = request.form.get("action")
        problem_id = request.form.get("problem_id")
        if action == "delete":
            data["problems"] = [problem for problem in data.get("problems", []) if problem.get("id") != problem_id]
            flash("Đã xóa bài thi đấu.", "success")
        else:
            examples = [{"input": request.form.get("example_input", ""), "output": request.form.get("example_output", "")}]
            test_cases = examples + [{"input": request.form.get("test_input", ""), "output": request.form.get("test_output", "")}]
            payload = {
                "title": request.form.get("title", "").strip(),
                "difficulty": request.form.get("difficulty", "easy"),
                "description": request.form.get("description", "").strip(),
                "input_format": request.form.get("input_format", "").strip(),
                "output_format": request.form.get("output_format", "").strip(),
                "examples": examples,
                "test_cases": test_cases,
                "tags": [tag.strip() for tag in request.form.get("tags", "").split(",") if tag.strip()],
                "points": int(request.form.get("points", 10) or 10),
                "updated_at": now_iso(),
            }
            if action == "update" and problem_id:
                for problem in data.get("problems", []):
                    if problem.get("id") == problem_id:
                        problem.update(payload)
                        break
            else:
                payload.update({"id": new_id("p_"), "created_by": session["user_id"], "created_at": now_iso()})
                data.setdefault("problems", []).append(payload)
            flash("Đã lưu bài thi đấu.", "success")
        write_json("contest_problems.json", data)
        return redirect(url_for("teacher.contest"))

    submissions = read_json("contest_submissions.json").get("submissions", [])
    students = {student["id"]: student for student in get_students()}
    return render_template("teacher/contest.html", **teacher_context(), problems=data.get("problems", []), submissions=submissions, students=students)


@teacher_bp.route("/students")
@login_required
@role_required("teacher")
def students():
    query = request.args.get("q", "").lower()
    grade = request.args.get("grade", "")
    students_list = [summarize_student(student) for student in get_students()]
    if query:
        students_list = [student for student in students_list if query in student.get("name", "").lower() or query in student.get("email", "").lower()]
    if grade:
        students_list = [student for student in students_list if student.get("grade") == grade]
    sort = request.args.get("sort", "name")
    students_list = sorted(students_list, key=lambda item: item.get(sort, 0 if sort != "name" else ""))
    return render_template("teacher/manage_students.html", **teacher_context(), students=students_list)


@teacher_bp.route("/students/<student_id>")
@login_required
@role_required("teacher")
def student_detail(student_id):
    student = next((item for item in get_students() if item.get("id") == student_id), None)
    if not student:
        flash("Không tìm thấy học sinh.", "danger")
        return redirect(url_for("teacher.students"))
    grade_lessons = get_lessons(student.get("grade"))
    return render_template(
        "teacher/student_detail.html",
        **teacher_context(),
        student=summarize_student(student),
        lessons=grade_lessons,
        quiz_results=student_quiz_results(student_id),
        lab_submissions=student_lab_submissions(student_id),
        contest_submissions=student_contest_submissions(student_id),
        completion=completion_percent(student_id, student.get("grade")),
    )


@teacher_bp.route("/reports")
@login_required
@role_required("teacher")
def reports():
    students = [summarize_student(student) for student in get_students()]
    grade = request.args.get("grade", "")
    if grade:
        students = [student for student in students if student.get("grade") == grade]
    lab_submissions = read_json("lab_submissions.json").get("submissions", [])
    contest_submissions = read_json("contest_submissions.json").get("submissions", [])
    top_students = sorted(students, key=lambda item: item.get("points", 0) + item.get("contest_score", 0), reverse=True)[:10]
    return render_template(
        "teacher/reports.html",
        **teacher_context(),
        students=students,
        top_students=top_students,
        class_completion=class_completion_series(),
        quiz_weeks=quiz_week_series(),
        lab_submissions=lab_submissions,
        contest_ac=len([item for item in contest_submissions if item.get("result") == "AC"]),
    )


@teacher_bp.route("/profile", methods=["GET", "POST"])
@login_required
@role_required("teacher")
def profile():
    users_data = read_json("users.json")
    teacher = current_user()
    if request.method == "POST":
        for user in users_data.get("users", []):
            if user.get("id") == session["user_id"]:
                user["name"] = request.form.get("name", user.get("name"))
                user["email"] = request.form.get("email", user.get("email"))
                user["school"] = request.form.get("school", user.get("school"))
                user["subject"] = request.form.get("subject", user.get("subject"))
                old_password = request.form.get("old_password")
                new_password = request.form.get("new_password")
                if old_password and new_password:
                    if check_password_hash(user.get("password_hash", ""), old_password):
                        user["password_hash"] = generate_password_hash(new_password)
                    else:
                        flash("Mật khẩu cũ không đúng.", "danger")
                        return redirect(url_for("teacher.profile"))
                session["name"] = user["name"]
                break
        write_json("users.json", users_data)
        flash("Hồ sơ giáo viên đã được cập nhật.", "success")
        return redirect(url_for("teacher.profile"))

    stats = {
        "lessons": len([lesson for lesson in get_lessons() if lesson.get("created_by") == teacher.get("id")]),
        "documents": len([doc for doc in read_json("documents.json").get("documents", []) if doc.get("uploaded_by") == teacher.get("id")]),
        "graded": len([lab for lab in read_json("lab_submissions.json").get("submissions", []) if lab.get("graded_by") == teacher.get("id")]),
    }
    return render_template("teacher/profile.html", **teacher_context(), stats=stats)


@teacher_bp.route("/game_questions", methods=["GET", "POST"])
@login_required
@role_required("teacher")
def game_questions():
    data = read_json("game_questions.json")
    questions = data.setdefault("millionaire", [])
    if request.method == "POST":
        action = request.form.get("action")
        question_id = request.form.get("question_id")
        if action == "delete":
            data["millionaire"] = [question for question in questions if question.get("id") != question_id]
            flash("Đã xóa câu hỏi game.", "success")
        else:
            options = [
                request.form.get("option_a", "").strip(),
                request.form.get("option_b", "").strip(),
                request.form.get("option_c", "").strip(),
                request.form.get("option_d", "").strip(),
            ]
            payload = {
                "grade": request.form.get("grade", "6"),
                "difficulty": request.form.get("difficulty", "easy"),
                "question": request.form.get("question", "").strip(),
                "options": options,
                "correct_index": int(request.form.get("correct_index", 0) or 0),
                "explanation": request.form.get("explanation", "").strip(),
                "topic": request.form.get("topic", "").strip(),
                "updated_at": now_iso(),
            }
            if action == "update" and question_id:
                for question in questions:
                    if question.get("id") == question_id:
                        question.update(payload)
                        break
                flash("Đã cập nhật câu hỏi game.", "success")
            else:
                payload.update({"id": new_id("mq_"), "created_by": session["user_id"], "created_at": now_iso()})
                questions.append(payload)
                flash("Đã thêm câu hỏi game.", "success")
        write_json("game_questions.json", data)
        return redirect(url_for("teacher.game_questions"))

    grade = request.args.get("grade", "")
    difficulty = request.args.get("difficulty", "")
    filtered = questions
    if grade:
        filtered = [question for question in filtered if question.get("grade") == grade]
    if difficulty:
        filtered = [question for question in filtered if question.get("difficulty") == difficulty]
    edit_id = request.args.get("edit", "")
    edit_question = next((question for question in questions if question.get("id") == edit_id), None)
    return render_template("teacher/game_questions.html", **teacher_context(), questions=filtered, edit_question=edit_question)
