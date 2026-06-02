import random
from datetime import datetime

from flask import Blueprint, flash, jsonify, redirect, render_template, request, session, url_for

from auth import login_required, role_required
from utils import add_xp_to_user, new_id, now_iso, read_json, update_leaderboard, write_json


game_bp = Blueprint("game", __name__)


def get_prize_ladder():
    return [
        1_000, 2_000, 3_000, 5_000, 10_000,
        20_000, 40_000, 80_000, 125_000, 250_000,
        500_000, 1_000_000, 2_000_000, 5_000_000, 10_000_000,
    ]


def game_score_rows(game=None):
    scores = read_json("game_scores.json").get("scores", [])
    if game:
        return [score for score in scores if score.get("game") == game]
    return scores


def personal_game_stats(user_id):
    stats = {
        "millionaire": 0,
        "millionaire_plays": 0,
        "virus_wins": 0,
        "virus_plays": 0,
    }
    for score in game_score_rows():
        if score.get("user_id") != user_id:
            continue
        if score.get("game") == "millionaire":
            stats["millionaire"] = max(stats["millionaire"], score.get("score", 0))
            stats["millionaire_plays"] += 1
        if score.get("game") == "virus":
            stats["virus_plays"] += 1
            if score.get("won"):
                stats["virus_wins"] += 1
    return stats


def get_millionaire_leaderboard(top=10):
    best = {}
    for score in game_score_rows("millionaire"):
        user_id = score.get("user_id")
        if user_id not in best or score.get("score", 0) > best[user_id].get("score", 0):
            best[user_id] = score
    return sorted(best.values(), key=lambda row: row.get("score", 0), reverse=True)[:top]


def get_virus_leaderboard(top=10):
    wins = {}
    for score in game_score_rows("virus"):
        if not score.get("won"):
            continue
        user_id = score.get("user_id")
        wins.setdefault(user_id, {
            "user_id": user_id,
            "user_name": score.get("user_name"),
            "wins": 0,
            "best_time": 999999,
        })
        wins[user_id]["wins"] += 1
        wins[user_id]["best_time"] = min(wins[user_id]["best_time"], score.get("elapsed_s", 999999))
    return sorted(wins.values(), key=lambda row: (-row.get("wins", 0), row.get("best_time", 999999)))[:top]


def save_game_score(payload, xp_reward=0):
    scores_data = read_json("game_scores.json")
    prior_scores = [score for score in scores_data.get("scores", []) if score.get("user_id") == session["user_id"]]
    payload.update({
        "id": new_id("gs_"),
        "user_id": session["user_id"],
        "user_name": session.get("name", "Người chơi"),
        "played_at": now_iso(),
    })
    scores_data.setdefault("scores", []).append(payload)
    write_json("game_scores.json", scores_data)

    if payload["game"] == "millionaire":
        update_leaderboard("millionaire", session["user_id"], session.get("name", "Người chơi"), payload.get("score", 0))
    elif payload["game"] == "virus" and payload.get("won"):
        update_leaderboard("virus", session["user_id"], session.get("name", "Người chơi"), 1)

    bonus = 20 if not prior_scores else 0
    add_xp_to_user(session["user_id"], xp_reward + bonus)


def format_elapsed(seconds):
    minutes, rest = divmod(max(seconds, 0), 60)
    return f"{minutes:02d}:{rest:02d}"


@game_bp.route("/")
@login_required
@role_required("student")
def hub():
    user_id = session["user_id"]
    questions = read_json("game_questions.json").get("millionaire", [])
    clues = read_json("virus_maps.json").get("tech_clues", [])
    leaderboard = {
        "millionaire": get_millionaire_leaderboard(5),
        "virus": get_virus_leaderboard(5),
        "overall": read_json("game_leaderboard.json").get("overall", [])[:5],
    }
    return render_template(
        "games/hub.html",
        personal_best=personal_game_stats(user_id),
        leaderboard=leaderboard,
        question_count=len(questions),
        map_count=3,
        clue_count=len(clues),
    )


@game_bp.route("/leaderboard")
@login_required
@role_required("student")
def leaderboard():
    return render_template(
        "games/leaderboard.html",
        millionaire=get_millionaire_leaderboard(20),
        virus=get_virus_leaderboard(20),
        overall=read_json("game_leaderboard.json").get("overall", [])[:20],
    )


@game_bp.route("/millionaire")
@login_required
@role_required("student")
def millionaire_intro():
    stats = personal_game_stats(session["user_id"])
    return render_template(
        "games/millionaire.html",
        personal_best=stats["millionaire"],
        top_three=get_millionaire_leaderboard(3),
    )


@game_bp.route("/millionaire/play")
@login_required
@role_required("student")
def millionaire_play():
    grade = request.args.get("grade", "all")
    pool = read_json("game_questions.json").get("millionaire", [])
    if grade != "all":
        pool = [question for question in pool if question.get("grade") == grade]

    easy = [question for question in pool if question.get("difficulty") == "easy"]
    medium = [question for question in pool if question.get("difficulty") == "medium"]
    hard = [question for question in pool if question.get("difficulty") == "hard"]
    random.shuffle(easy)
    random.shuffle(medium)
    random.shuffle(hard)
    selected = easy[:5] + medium[:6] + hard[:4]
    if len(selected) < 15:
        flash("Chưa đủ 15 câu hỏi cho cấp độ này.", "warning")
        return redirect(url_for("game.millionaire_intro"))

    prepared = []
    for question in selected:
        options = list(question["options"])
        correct_text = options[question["correct_index"]]
        random.shuffle(options)
        prepared.append({
            **question,
            "options": options,
            "correct_index": options.index(correct_text),
        })

    session["millionaire_questions"] = prepared
    session["millionaire_current"] = 0
    session["millionaire_score"] = 0
    session["millionaire_lifelines"] = {
        "fifty_fifty": True,
        "ask_class": True,
        "call_friend": True,
    }
    session["millionaire_grade"] = grade
    session["millionaire_used_lifelines"] = []
    session["millionaire_result"] = None
    session.modified = True

    return render_template(
        "games/millionaire_play.html",
        question=prepared[0],
        q_number=1,
        total=15,
        score=0,
        lifelines=session["millionaire_lifelines"],
        prizes=get_prize_ladder(),
        safe_points=[4, 9],
    )


@game_bp.post("/millionaire/answer")
@login_required
@role_required("student")
def millionaire_answer():
    data = request.get_json() or {}
    chosen_index = int(data.get("answer_index", -1))
    questions = session.get("millionaire_questions", [])
    current = session.get("millionaire_current", 0)
    if current >= len(questions):
        return jsonify({"error": "game over"}), 400

    question = questions[current]
    is_correct = chosen_index == question["correct_index"]
    prizes = get_prize_ladder()
    current_prize = prizes[current]
    safe_prize = prizes[9] if current >= 9 else prizes[4] if current >= 4 else 0
    response = {
        "correct": is_correct,
        "correct_index": question["correct_index"],
        "explanation": question.get("explanation", ""),
        "current_prize": current_prize,
        "safe_prize": safe_prize,
        "is_last": current == 14,
    }

    if is_correct:
        session["millionaire_score"] = current_prize
        session["millionaire_current"] = current + 1
        if current == 14:
            used = session.get("millionaire_used_lifelines", [])
            save_game_score({
                "game": "millionaire",
                "score": current_prize,
                "won": True,
                "grade": session.get("millionaire_grade", "all"),
                "used_lifelines": used,
            }, xp_reward=current_prize // 1000 + 500)
            session["millionaire_result"] = {
                "score": current_prize,
                "q_reached": 15,
                "won": True,
                "grade": session.get("millionaire_grade", "all"),
            }
            response.update({"game_over": True, "won": True, "result_url": url_for("game.millionaire_result")})
        else:
            response.update({
                "next_question": questions[current + 1],
                "q_number": current + 2,
                "score": current_prize,
            })
    else:
        save_game_score({
            "game": "millionaire",
            "score": safe_prize,
            "won": False,
            "grade": session.get("millionaire_grade", "all"),
            "used_lifelines": session.get("millionaire_used_lifelines", []),
        }, xp_reward=safe_prize // 1000)
        session["millionaire_result"] = {
            "score": safe_prize,
            "q_reached": current + 1,
            "won": False,
            "grade": session.get("millionaire_grade", "all"),
        }
        response.update({"game_over": True, "won": False, "final_score": safe_prize, "result_url": url_for("game.millionaire_result")})
    session.modified = True
    return jsonify(response)


@game_bp.post("/millionaire/lifeline")
@login_required
@role_required("student")
def millionaire_lifeline():
    data = request.get_json() or {}
    lifeline = data.get("type")
    lifelines = session.get("millionaire_lifelines", {})
    if not lifelines.get(lifeline):
        return jsonify({"error": "Đã dùng quyền này rồi."}), 400

    questions = session.get("millionaire_questions", [])
    current = session.get("millionaire_current", 0)
    if not questions or current >= len(questions):
        return jsonify({"error": "Phiên chơi không hợp lệ."}), 400

    question = questions[current]
    correct = question["correct_index"]
    lifelines[lifeline] = False
    used = session.setdefault("millionaire_used_lifelines", [])
    used.append(lifeline)
    session["millionaire_lifelines"] = lifelines
    session.modified = True

    if lifeline == "fifty_fifty":
        wrong = [index for index in range(len(question["options"])) if index != correct]
        random.shuffle(wrong)
        keep_wrong = wrong[0]
        return jsonify({"hide_indices": [index for index in wrong if index != keep_wrong]})
    if lifeline == "ask_class":
        correct_pct = random.randint(60, 80)
        remaining = 100 - correct_pct
        wrong = [index for index in range(len(question["options"])) if index != correct]
        distribution = [0] * len(question["options"])
        distribution[correct] = correct_pct
        cuts = sorted(random.sample(range(1, remaining), len(wrong) - 1))
        parts = [cuts[0], *[cuts[i] - cuts[i - 1] for i in range(1, len(cuts))], remaining - cuts[-1]]
        for index, pct in zip(wrong, parts):
            distribution[index] = pct
        return jsonify({"distribution": distribution})
    if lifeline == "call_friend":
        confidence = random.choice(["chắc chắn", "khá chắc", "nghĩ là"])
        letter = ["A", "B", "C", "D"][correct]
        return jsonify({"message": f"Mình {confidence} là đáp án {letter}: {question['options'][correct]}."})
    return jsonify({"error": "Quyền trợ giúp không hợp lệ."}), 400


@game_bp.route("/millionaire/result")
@login_required
@role_required("student")
def millionaire_result():
    result = session.get("millionaire_result") or {
        "score": session.get("millionaire_score", 0),
        "q_reached": session.get("millionaire_current", 0),
        "won": False,
        "grade": session.get("millionaire_grade", "all"),
    }
    for key in [
        "millionaire_questions", "millionaire_current", "millionaire_score",
        "millionaire_lifelines", "millionaire_grade", "millionaire_used_lifelines",
        "millionaire_result",
    ]:
        session.pop(key, None)
    return render_template(
        "games/millionaire_result.html",
        result=result,
        leaderboard=get_millionaire_leaderboard(5),
        prizes=get_prize_ladder(),
    )


@game_bp.route("/millionaire/quit")
@login_required
@role_required("student")
def millionaire_quit():
    score = session.get("millionaire_score", 0)
    save_game_score({
        "game": "millionaire",
        "score": score,
        "won": False,
        "grade": session.get("millionaire_grade", "all"),
        "used_lifelines": session.get("millionaire_used_lifelines", []),
    }, xp_reward=score // 1000)
    session["millionaire_result"] = {
        "score": score,
        "q_reached": session.get("millionaire_current", 0),
        "won": False,
        "grade": session.get("millionaire_grade", "all"),
    }
    return redirect(url_for("game.millionaire_result"))


def generate_virus_map(rows, cols, n_virus):
    total = rows * cols
    virus_positions = set(random.sample(range(total), n_virus))
    hint_grid = []
    for index in range(total):
        if index in virus_positions:
            hint_grid.append(-1)
            continue
        row, col = divmod(index, cols)
        count = 0
        for delta_row in [-1, 0, 1]:
            for delta_col in [-1, 0, 1]:
                if delta_row == 0 and delta_col == 0:
                    continue
                next_row = row + delta_row
                next_col = col + delta_col
                if 0 <= next_row < rows and 0 <= next_col < cols and next_row * cols + next_col in virus_positions:
                    count += 1
        hint_grid.append(count)
    return {
        "rows": rows,
        "cols": cols,
        "n_virus": n_virus,
        "virus_positions": list(virus_positions),
        "hint_grid": hint_grid,
    }


def flood_reveal(index, rows, cols, hint_grid, revealed):
    if index in revealed:
        return revealed
    revealed.add(index)
    if hint_grid[index] == 0:
        row, col = divmod(index, cols)
        for delta_row, delta_col in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            next_row = row + delta_row
            next_col = col + delta_col
            if 0 <= next_row < rows and 0 <= next_col < cols:
                next_index = next_row * cols + next_col
                if next_index not in revealed and hint_grid[next_index] != -1:
                    flood_reveal(next_index, rows, cols, hint_grid, revealed)
    return revealed


def calculate_elapsed(start_iso):
    if not start_iso:
        return 0
    return int((datetime.now() - datetime.fromisoformat(start_iso)).total_seconds())


@game_bp.route("/virus")
@login_required
@role_required("student")
def virus_intro():
    stats = personal_game_stats(session["user_id"])
    total = stats["virus_plays"]
    win_rate = round(stats["virus_wins"] / total * 100) if total else 0
    return render_template("games/virus.html", stats=stats, win_rate=win_rate)


@game_bp.route("/virus/play")
@login_required
@role_required("student")
def virus_play():
    difficulty = request.args.get("difficulty", "easy")
    config = {
        "easy": {"rows": 6, "cols": 6, "n_virus": 5},
        "medium": {"rows": 8, "cols": 8, "n_virus": 10},
        "hard": {"rows": 10, "cols": 10, "n_virus": 18},
    }.get(difficulty, {"rows": 6, "cols": 6, "n_virus": 5})
    game_map = generate_virus_map(**config)
    clues = read_json("virus_maps.json").get("tech_clues", [])
    random.shuffle(clues)
    session["virus_map"] = game_map
    session["virus_revealed"] = []
    session["virus_flagged"] = []
    session["virus_difficulty"] = difficulty
    session["virus_start_time"] = now_iso()
    session["virus_result"] = None
    session.modified = True
    return render_template("games/virus_play.html", difficulty=difficulty, clues=clues[:5], **config)


@game_bp.post("/virus/reveal")
@login_required
@role_required("student")
def virus_reveal():
    data = request.get_json() or {}
    index = int(data.get("index", -1))
    game_map = session.get("virus_map")
    if not game_map:
        return jsonify({"error": "Phiên chơi đã kết thúc."}), 400

    hint_grid = game_map.get("hint_grid", [])
    virus_positions = set(game_map.get("virus_positions", []))
    revealed = set(session.get("virus_revealed", []))
    flagged = set(session.get("virus_flagged", []))
    rows = game_map.get("rows", 6)
    cols = game_map.get("cols", 6)
    if index in flagged or index in revealed or index < 0 or index >= len(hint_grid):
        return jsonify({"error": "Ô này không thể mở."}), 400

    if index in virus_positions:
        elapsed = calculate_elapsed(session.get("virus_start_time"))
        save_game_score({
            "game": "virus",
            "won": False,
            "difficulty": session.get("virus_difficulty", "easy"),
            "elapsed_s": elapsed,
        }, xp_reward=0)
        session["virus_result"] = {
            "won": False,
            "elapsed": elapsed,
            "difficulty": session.get("virus_difficulty", "easy"),
            "xp": 0,
        }
        session.pop("virus_map", None)
        return jsonify({
            "hit_virus": True,
            "virus_positions": list(virus_positions),
            "hint_grid": hint_grid,
            "game_over": True,
            "won": False,
            "result_url": url_for("game.virus_result"),
        })

    revealed = flood_reveal(index, rows, cols, hint_grid, revealed)
    session["virus_revealed"] = list(revealed)
    total_safe = rows * cols - len(virus_positions)
    won = len(revealed) == total_safe
    response = {
        "hit_virus": False,
        "newly_revealed": list(revealed),
        "hint_grid": hint_grid,
        "game_over": won,
        "won": won,
        "safe_remaining": total_safe - len(revealed),
    }
    if won:
        elapsed = calculate_elapsed(session.get("virus_start_time"))
        difficulty = session.get("virus_difficulty", "easy")
        xp = {"easy": 50, "medium": 120, "hard": 250}.get(difficulty, 50)
        save_game_score({
            "game": "virus",
            "won": True,
            "difficulty": difficulty,
            "elapsed_s": elapsed,
        }, xp_reward=xp)
        session["virus_result"] = {
            "won": True,
            "elapsed": elapsed,
            "difficulty": difficulty,
            "xp": xp,
        }
        session.pop("virus_map", None)
        response["result_url"] = url_for("game.virus_result")
    session.modified = True
    return jsonify(response)


@game_bp.post("/virus/flag")
@login_required
@role_required("student")
def virus_flag():
    data = request.get_json() or {}
    index = int(data.get("index", -1))
    revealed = set(session.get("virus_revealed", []))
    flagged = set(session.get("virus_flagged", []))
    if index in revealed:
        return jsonify({"error": "Ô đã mở."}), 400
    if index in flagged:
        flagged.discard(index)
        action = "unflagged"
    else:
        flagged.add(index)
        action = "flagged"
    session["virus_flagged"] = list(flagged)
    virus_positions = set(session.get("virus_map", {}).get("virus_positions", []))
    session.modified = True
    return jsonify({"action": action, "flag_count": len(flagged), "all_correct": flagged == virus_positions})


@game_bp.route("/virus/result")
@login_required
@role_required("student")
def virus_result():
    result = session.get("virus_result") or {"won": False, "elapsed": 0, "difficulty": "easy", "xp": 0}
    clues = read_json("virus_maps.json").get("tech_clues", [])[:5]
    result["elapsed_text"] = format_elapsed(result.get("elapsed", 0))
    for key in ["virus_map", "virus_revealed", "virus_flagged", "virus_difficulty", "virus_start_time", "virus_result"]:
        session.pop(key, None)
    return render_template("games/virus_result.html", result=result, clues=clues, leaderboard=get_virus_leaderboard(5))
