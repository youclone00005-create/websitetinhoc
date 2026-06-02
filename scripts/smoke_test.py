import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import app


def assert_ok(client, path):
    response = client.get(path)
    assert response.status_code == 200, f"{path}: {response.status_code}"


def login(client, email, role):
    response = client.post("/auth/login", data={
        "email": email,
        "password": "123456",
        "role": role,
    }, follow_redirects=True)
    assert response.status_code == 200, f"login {role}: {response.status_code}"


with app.test_client() as client:
    assert_ok(client, "/")
    assert_ok(client, "/auth/login")
    assert_ok(client, "/auth/register")

    login(client, "an@example.com", "student")
    for path in [
        "/student/dashboard",
        "/student/lessons",
        "/student/lesson/l601",
        "/student/quiz/l601",
        "/student/documents",
        "/student/documents/d001",
        "/student/lab",
        "/student/lab/python",
        "/student/lab/html",
        "/student/lab/scratch",
        "/student/lab/basic",
        "/student/contest",
        "/student/contest/p001",
        "/student/career",
        "/student/career/quiz",
        "/student/profile",
        "/games/",
        "/games/leaderboard",
        "/games/millionaire",
        "/games/millionaire/play?grade=all",
    ]:
        assert_ok(client, path)
    assert client.post("/games/millionaire/lifeline", json={"type": "fifty_fifty"}).status_code == 200
    assert client.post("/games/millionaire/answer", json={"answer_index": 0}).status_code == 200
    for path in [
        "/games/virus",
        "/games/virus/play?difficulty=easy",
    ]:
        assert_ok(client, path)
    assert client.post("/games/virus/flag", json={"index": 0}).status_code == 200
    assert client.post("/games/virus/flag", json={"index": 0}).status_code == 200
    assert client.post("/games/virus/reveal", json={"index": 1}).status_code == 200
    career_payload = {f"cq{index}": "software" for index in range(1, 11)}
    assert client.post("/student/career/quiz", data=career_payload).status_code == 200

    client.get("/auth/logout")
    login(client, "binh@example.com", "teacher")
    for path in [
        "/teacher/dashboard",
        "/teacher/lessons",
        "/teacher/lessons/l601/quiz",
        "/teacher/documents",
        "/teacher/documents/d001",
        "/teacher/lab",
        "/teacher/grade_lab",
        "/teacher/contest",
        "/teacher/students",
        "/teacher/students/u001",
        "/teacher/reports",
        "/teacher/profile",
        "/teacher/game_questions",
    ]:
        assert_ok(client, path)

print("Smoke test passed.")
