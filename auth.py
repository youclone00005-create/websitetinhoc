from functools import wraps

from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from utils import new_id, now_iso, read_json, write_json


auth_bp = Blueprint("auth", __name__)


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            flash("Vui lòng đăng nhập để tiếp tục.", "warning")
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)
    return wrapped


def role_required(role):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if session.get("role") != role:
                flash("Bạn không có quyền truy cập khu vực này.", "danger")
                return redirect(url_for("auth.login"))
            return view(*args, **kwargs)
        return wrapped
    return decorator


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        role = request.form.get("role", "student")
        users = read_json("users.json").get("users", [])
        user = next((item for item in users if item.get("email", "").lower() == email and item.get("role") == role), None)

        if not user or not check_password_hash(user.get("password_hash", ""), password):
            flash("Email, mật khẩu hoặc vai trò chưa đúng.", "danger")
            return render_template("auth/login.html")

        session["user_id"] = user["id"]
        session["role"] = user["role"]
        session["name"] = user["name"]
        flash(f"Chào mừng {user['name']} quay lại!", "success")
        return redirect(url_for("teacher.dashboard" if role == "teacher" else "student.dashboard"))

    return render_template("auth/login.html")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        role = request.form.get("role", "student")
        email = request.form.get("email", "").strip().lower()
        name = request.form.get("name", "").strip()
        password = request.form.get("password", "")
        users_data = read_json("users.json")
        users = users_data.setdefault("users", [])

        if any(user.get("email", "").lower() == email and user.get("role") == role for user in users):
            flash("Email này đã được dùng cho vai trò đã chọn.", "danger")
            return render_template("auth/register.html")

        user = {
            "id": new_id("t_" if role == "teacher" else "u_"),
            "name": name,
            "email": email,
            "password_hash": generate_password_hash(password),
            "role": role,
            "avatar_color": request.form.get("avatar_color", "#00d4ff"),
            "created_at": now_iso(),
        }

        if role == "teacher":
            user.update({
                "subject": request.form.get("subject", "Tin học"),
                "school": request.form.get("school", "Trường THCS Pixel"),
            })
        else:
            user.update({
                "grade": request.form.get("grade", "6"),
                "class_name": request.form.get("class_name", "6A1"),
                "points": 0,
                "badges": [],
            })

        users.append(user)
        write_json("users.json", users_data)
        session["user_id"] = user["id"]
        session["role"] = role
        session["name"] = name
        flash("Tài khoản đã sẵn sàng.", "success")
        return redirect(url_for("teacher.dashboard" if role == "teacher" else "student.dashboard"))

    return render_template("auth/register.html")


@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("Bạn đã đăng xuất.", "info")
    return redirect(url_for("landing"))
