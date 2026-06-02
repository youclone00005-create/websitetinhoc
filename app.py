import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from flask import Flask, jsonify, render_template, request

from auth import auth_bp
from game import game_bp
from student import student_bp
from teacher import teacher_bp
from utils import ensure_data_files


BLOCKED_PYTHON_PATTERNS = re.compile(
    r"\b(import\s+(os|sys|subprocess|socket|pathlib|shutil)|from\s+(os|sys|subprocess|socket|pathlib|shutil)\s+import|open\s*\(|__import__|eval\s*\(|exec\s*\()",
    re.IGNORECASE,
)


def create_app():
    app = Flask(__name__)
    app.secret_key = os.environ.get("SECRET_KEY", "pixeledu_secret_2024")
    ensure_data_files()

    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(student_bp, url_prefix="/student")
    app.register_blueprint(teacher_bp, url_prefix="/teacher")
    app.register_blueprint(game_bp, url_prefix="/games")

    @app.route("/")
    def landing():
        return render_template("landing.html")

    @app.post("/api/run_python")
    def run_python():
        code = request.json.get("code", "") if request.is_json else request.form.get("code", "")
        if BLOCKED_PYTHON_PATTERNS.search(code):
            return jsonify({"output": "", "error": "Mã có lệnh không được phép trong phòng Lab."}), 400

        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "student_code.py"
            path.write_text(code, encoding="utf-8")
            try:
                completed = subprocess.run(
                    [sys.executable, str(path)],
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    timeout=5,
                    cwd=temp_dir,
                )
            except subprocess.TimeoutExpired:
                return jsonify({"output": "", "error": "Chương trình chạy quá 5 giây."}), 408

        return jsonify({"output": completed.stdout, "error": completed.stderr})

    return app


app = create_app()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "1") == "1"
    app.run(host="0.0.0.0", port=port, debug=debug)
