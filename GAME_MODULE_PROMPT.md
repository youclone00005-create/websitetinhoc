# 🎮 GAME MODULE — PROMPT CHI TIẾT TRIỂN KHAI 2 GAME TIN HỌC THCS

> Bổ sung vào dự án Flask hiện có. Đọc kỹ từng phần trước khi code.

---

## 📌 TỔNG QUAN MODULE GAME

Thêm mục **Game** vào hệ thống website học tập Tin học THCS gồm 2 game:
1. **Ai là triệu phú Tin học** — Trắc nghiệm kiến thức 15 câu, leo thang điểm
2. **Truy tìm Virus Máy tính** — Dò tìm virus trên lưới ô, kết hợp kiến thức bảo mật

Dữ liệu lưu **JSON file**, framework **Flask + Python**, giao diện **Jinja2 template**.

---

## 🗂️ CẤU TRÚC FILE BỔ SUNG

```
tinhoc_thcs/
│
├── game.py                          # Blueprint game (mới)
│
├── data/
│   ├── game_questions.json          # Ngân hàng câu hỏi triệu phú (mới)
│   ├── virus_maps.json              # Cấu hình bản đồ virus (mới)
│   ├── game_scores.json             # Lưu điểm cao & lịch sử chơi (mới)
│   └── game_leaderboard.json        # Bảng xếp hạng tổng hợp (mới)
│
└── templates/
    └── games/
        ├── hub.html                 # Trang chọn game (mới)
        ├── millionaire.html         # Game triệu phú (mới)
        ├── millionaire_play.html    # Màn chơi chính (mới)
        ├── millionaire_result.html  # Kết quả sau khi chơi (mới)
        ├── virus.html               # Game truy tìm virus (mới)
        ├── virus_play.html          # Màn chơi chính (mới)
        ├── virus_result.html        # Kết quả sau khi chơi (mới)
        └── leaderboard.html         # Bảng xếp hạng chung (mới)
```

---

## ⚙️ ĐĂNG KÝ BLUEPRINT VÀO `app.py`

```python
# Thêm vào app.py hiện có
from game import game_bp
app.register_blueprint(game_bp, url_prefix='/games')
```

---

## ⚙️ FILE `game.py` — BLUEPRINT TỔNG THỂ

```python
from flask import Blueprint, render_template, session, redirect, url_for, request, jsonify
from utils import read_json, write_json
from datetime import datetime
import random, uuid

game_bp = Blueprint('game', __name__)

# Decorator kiểm tra đăng nhập (chỉ học sinh mới chơi được)
def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated
```

---

## 🎨 THIẾT KẾ GIAO DIỆN GAME HUB

### Trang chọn game (`/games/`) — `hub.html`

**Layout:** Full width, không dùng sidebar — không gian game riêng biệt

**Phối màu Game Hub:**
- Nền: `var(--bg-primary)` tối
- Header gradient text: `#00d4ff → #8b5cf6`
- Card game 1 (Triệu phú): viền gradient vàng `#f59e0b → #ef4444`
- Card game 2 (Virus): viền gradient đỏ-tím `#ef4444 → #8b5cf6`

**Bố cục:**
```
[← Quay về Dashboard]

[ TIÊU ĐỀ TO: 🎮 Khu Vực Game ]
[ Subtitle: Học Tin học qua trò chơi — vừa vui vừa ghi điểm XP ]

[ CARD TRIỆU PHÚ lớn ] [ CARD VIRUS lớn ]
  - Icon 💰 to 80px       - Icon 🦠 to 80px
  - Tên game              - Tên game
  - Mô tả ngắn            - Mô tả ngắn
  - Thống kê: Số câu hỏi  - Thống kê: Số bản đồ
  - Điểm cao cá nhân      - Số lần thắng
  - [🚀 Chơi ngay]        - [🚀 Chơi ngay]

[ BẢNG XẾP HẠNG MINI — Top 5 toàn trường ]
[ Tab: Triệu phú | Virus | Tổng hợp ]

[ THÀNH TÍCH CÁ NHÂN — huy hiệu đã mở khoá ]
```

**Route:**
```python
@game_bp.route('/')
@login_required
def hub():
    scores = read_json('game_scores.json')
    leaderboard = read_json('game_leaderboard.json')
    user_id = session['user_id']
    
    # Lấy điểm cao cá nhân
    personal_best = {
        'millionaire': 0,
        'virus_wins': 0
    }
    for s in scores.get('scores', []):
        if s['user_id'] == user_id:
            if s['game'] == 'millionaire':
                personal_best['millionaire'] = max(
                    personal_best['millionaire'], s['score']
                )
            elif s['game'] == 'virus' and s.get('won'):
                personal_best['virus_wins'] += 1
    
    return render_template('games/hub.html',
        leaderboard=leaderboard,
        personal_best=personal_best
    )
```

---

---

# GAME 1: AI LÀ TRIỆU PHÚ TIN HỌC

---

## 📐 THIẾT KẾ GIAO DIỆN — TRIỆU PHÚ

### Màn hình chờ (`/games/millionaire`) — `millionaire.html`

**Phối màu:** Nền tối, hiệu ứng ánh vàng — gợi cảm giác sân khấu game show

```
[ LOGO GAME — font Orbitron, gradient vàng-cam ]
[ AI LÀ TRIỆU PHÚ TIN HỌC ]

[ Chọn cấp độ ]
  [Lớp 6] [Lớp 7] [Lớp 8] [Lớp 9] [Tổng hợp tất cả]
  (tab pill, active = gradient vàng)

[ Thông tin luật chơi — accordion ]
  ✦ 15 câu hỏi từ dễ đến khó
  ✦ 3 quyền trợ giúp: 50:50 / Hỏi cả lớp / Gọi bạn thân
  ✦ 2 mốc an toàn: câu 5 và câu 10
  ✦ Mỗi câu có 30 giây để trả lời
  ✦ Điểm thưởng cộng vào XP tài khoản

[ Điểm cao của bạn: 500.000 điểm ]
[ Top 3 bạn bè cùng lớp mini ]

[ 🚀 BẮT ĐẦU CHƠI — nút to gradient vàng ]
```

**Route:**
```python
@game_bp.route('/millionaire')
@login_required
def millionaire_intro():
    scores = read_json('game_scores.json')
    user_id = session['user_id']
    best = max(
        [s['score'] for s in scores.get('scores', [])
         if s['user_id'] == user_id and s['game'] == 'millionaire'],
        default=0
    )
    return render_template('games/millionaire.html', personal_best=best)
```

---

### Màn chơi chính (`/games/millionaire/play`) — `millionaire_play.html`

**Bố cục toàn màn hình (không có navbar/sidebar):**

```
┌─────────────────────────────────────────────────────────┐
│  [Logo nhỏ]                    [❌ Bỏ cuộc]             │
├─────────────────────────────────────────────────────────┤
│                                                          │
│   [⏱ 28s]  ████████████████░░░░  (thanh thời gian cyan) │
│                                                          │
│   Câu 3 / 15           💰 Đang có: 2.000 điểm          │
│                                                          │
│  ┌──────────────────────────────────────────────────┐   │
│  │  CPU là viết tắt của cụm từ nào sau đây?         │   │
│  └──────────────────────────────────────────────────┘   │
│                                                          │
│  [A. Central Processing Unit] [B. Computer Power Unit]  │
│  [C. Control Panel Unit     ] [D. Core Processor Unit]  │
│                                                          │
│  Quyền trợ giúp:                                        │
│  [50:50]  [🙋 Hỏi lớp]  [📞 Gọi bạn]                  │
│                                                          │
├─────────────────────────────────────────────────────────┤
│  THANG ĐIỂM (cuộn ngang):                               │
│  1k 2k 3k 5k [10k] 20k 40k 80k 125k 250k 500k 1tr...   │
│  (câu hiện tại highlight vàng, mốc an toàn = xanh lá)  │
└─────────────────────────────────────────────────────────┘
```

**Màu sắc từng trạng thái đáp án:**
- Bình thường: nền `#162040`, viền `#1e3a6e`, chữ trắng
- Hover: viền `#00d4ff`, nền `#0d2a45`
- Đang xử lý (sau click, 1.5s): viền + nền vàng cam `#f59e0b`
- Đúng: viền + nền xanh lá `#10b981`, chữ trắng, hiệu ứng pulse
- Sai: viền + nền đỏ `#ef4444`, câu đúng chuyển xanh lá

**Hiệu ứng quyền trợ giúp:**
- **50:50:** JS ẩn 2 đáp án sai ngẫu nhiên (opacity 0.15, pointer-events none)
- **Hỏi cả lớp:** Modal hiện bar chart 4 màu — % bình chọn A/B/C/D (random nhưng nghiêng về đúng)
- **Gọi bạn:** Modal hiện hộp chat giả: "Mình nghĩ là... [đáp án đúng]... nhưng không chắc lắm!"

**Âm thanh (tuỳ chọn — dùng Web Audio API):**
- Nhạc nền: tone sine loop nhẹ (tạo bằng JS, không cần file)
- Click đáp án: beep ngắn
- Đúng: ascending arpeggio
- Sai: descending buzz

---

## 🔧 LOGIC BACKEND — TRIỆU PHÚ

### Route khởi tạo game
```python
@game_bp.route('/millionaire/play', methods=['GET', 'POST'])
@login_required
def millionaire_play():
    if request.method == 'GET':
        grade = request.args.get('grade', 'all')
        
        # Lấy câu hỏi từ JSON, xáo trộn, chọn 15 câu
        questions_data = read_json('game_questions.json')
        pool = questions_data.get('millionaire', [])
        
        if grade != 'all':
            pool = [q for q in pool if q['grade'] == grade]
        
        # Sắp xếp theo độ khó rồi random trong mỗi nhóm
        easy   = [q for q in pool if q['difficulty'] == 'easy']
        medium = [q for q in pool if q['difficulty'] == 'medium']
        hard   = [q for q in pool if q['difficulty'] == 'hard']
        
        random.shuffle(easy)
        random.shuffle(medium)
        random.shuffle(hard)
        
        # 15 câu: 5 dễ + 6 trung bình + 4 khó
        selected = easy[:5] + medium[:6] + hard[:4]
        
        if len(selected) < 15:
            return redirect(url_for('game.millionaire_intro'))
        
        # Xáo trộn đáp án mỗi câu (giữ nguyên đáp án đúng)
        for q in selected:
            options = q['options'].copy()
            correct_text = options[q['correct_index']]
            random.shuffle(options)
            q['options'] = options
            q['correct_index'] = options.index(correct_text)
        
        # Lưu vào session
        session['millionaire_questions'] = selected
        session['millionaire_current']   = 0
        session['millionaire_score']     = 0
        session['millionaire_lifelines'] = {
            'fifty_fifty': True,
            'ask_class':   True,
            'call_friend': True
        }
        session['millionaire_grade']     = grade
        session['millionaire_id']        = str(uuid.uuid4())
        
        return render_template('games/millionaire_play.html',
            question   = selected[0],
            q_number   = 1,
            total      = 15,
            score      = 0,
            lifelines  = session['millionaire_lifelines'],
            prizes     = get_prize_ladder(),
            safe_points= [4, 9]  # index câu an toàn (0-based)
        )
```

### Route trả lời câu hỏi (AJAX)
```python
@game_bp.route('/millionaire/answer', methods=['POST'])
@login_required
def millionaire_answer():
    data = request.get_json()
    chosen_index = data.get('answer_index')
    
    questions = session.get('millionaire_questions', [])
    current   = session.get('millionaire_current', 0)
    
    if current >= len(questions):
        return jsonify({'error': 'game over'}), 400
    
    question = questions[current]
    is_correct = (chosen_index == question['correct_index'])
    
    prize_ladder = get_prize_ladder()
    current_prize = prize_ladder[current] if current < len(prize_ladder) else 0
    
    # Xác định điểm an toàn
    safe_prize = 0
    if current >= 9:
        safe_prize = prize_ladder[9]
    elif current >= 4:
        safe_prize = prize_ladder[4]
    
    response = {
        'correct':       is_correct,
        'correct_index': question['correct_index'],
        'explanation':   question.get('explanation', ''),
        'current_prize': current_prize,
        'safe_prize':    safe_prize,
        'is_last':       (current == 14)
    }
    
    if is_correct:
        session['millionaire_score']   = current_prize
        session['millionaire_current'] = current + 1
        
        if current == 14:
            # Thắng toàn bộ
            response['game_over'] = True
            response['won']       = True
            save_millionaire_score(current_prize, won=True)
        else:
            response['next_question'] = questions[current + 1]
            response['q_number']      = current + 2
    else:
        # Thua — về mốc an toàn
        final_score = safe_prize
        response['game_over']   = True
        response['won']         = False
        response['final_score'] = final_score
        save_millionaire_score(final_score, won=False)
        # Reset session
        session.pop('millionaire_questions', None)
    
    return jsonify(response)
```

### Route dùng quyền trợ giúp (AJAX)
```python
@game_bp.route('/millionaire/lifeline', methods=['POST'])
@login_required
def millionaire_lifeline():
    data      = request.get_json()
    lifeline  = data.get('type')  # 'fifty_fifty' | 'ask_class' | 'call_friend'
    lifelines = session.get('millionaire_lifelines', {})
    
    if not lifelines.get(lifeline):
        return jsonify({'error': 'Đã dùng quyền này rồi'}), 400
    
    questions = session.get('millionaire_questions', [])
    current   = session.get('millionaire_current', 0)
    question  = questions[current]
    correct   = question['correct_index']
    n_opts    = len(question['options'])
    
    lifelines[lifeline]           = False
    session['millionaire_lifelines'] = lifelines
    
    result = {}
    
    if lifeline == 'fifty_fifty':
        # Giữ lại đáp án đúng + 1 đáp án sai ngẫu nhiên
        wrong = [i for i in range(n_opts) if i != correct]
        random.shuffle(wrong)
        keep_wrong = wrong[0]
        result['hide_indices'] = [i for i in range(n_opts)
                                  if i != correct and i != keep_wrong]
    
    elif lifeline == 'ask_class':
        # Phân phối % nghiêng về đúng (60-80% cho đúng)
        correct_pct = random.randint(60, 80)
        rest        = 100 - correct_pct
        others      = sorted([random.randint(2, rest-4),
                               random.randint(2, rest-4)])
        others[1]   = rest - others[0]
        
        distribution = [0] * n_opts
        distribution[correct] = correct_pct
        wrong_indices = [i for i in range(n_opts) if i != correct]
        for idx, pct in zip(wrong_indices[:len(others)], others):
            distribution[idx] = pct
        
        result['distribution'] = distribution
    
    elif lifeline == 'call_friend':
        # Gợi ý về đáp án đúng với mức độ chắc chắn ngẫu nhiên
        confidence = random.choice(['chắc chắn', 'khá chắc', 'nghĩ là'])
        opt_letter = ['A', 'B', 'C', 'D'][correct]
        result['message'] = (
            f'Mình {confidence} là đáp án {opt_letter} — '
            f'"{question["options"][correct]}"... '
            f'nhưng bạn tự quyết định nhé!'
        )
    
    return jsonify(result)
```

### Route kết thúc game
```python
@game_bp.route('/millionaire/result')
@login_required
def millionaire_result():
    score      = session.get('millionaire_score', 0)
    q_reached  = session.get('millionaire_current', 0)
    grade      = session.get('millionaire_grade', 'all')
    
    # Lấy top 5 leaderboard
    leaderboard = get_millionaire_leaderboard(top=5)
    
    # Xoá session game
    for key in ['millionaire_questions','millionaire_current',
                 'millionaire_score','millionaire_lifelines',
                 'millionaire_grade','millionaire_id']:
        session.pop(key, None)
    
    return render_template('games/millionaire_result.html',
        score       = score,
        q_reached   = q_reached,
        grade       = grade,
        leaderboard = leaderboard,
        prizes      = get_prize_ladder()
    )
```

### Hàm tiện ích triệu phú
```python
def get_prize_ladder():
    return [
        1_000, 2_000, 3_000, 5_000, 10_000,       # mốc an toàn câu 5
        20_000, 40_000, 80_000, 125_000, 250_000,  # mốc an toàn câu 10
        500_000, 1_000_000, 2_000_000,
        5_000_000, 10_000_000                      # 1 tỷ điểm
    ]

def save_millionaire_score(score, won=False):
    scores = read_json('game_scores.json')
    if 'scores' not in scores:
        scores['scores'] = []
    
    scores['scores'].append({
        'id':         str(uuid.uuid4()),
        'user_id':    session['user_id'],
        'user_name':  session['name'],
        'game':       'millionaire',
        'score':      score,
        'won':        won,
        'played_at':  datetime.now().isoformat()
    })
    
    write_json('game_scores.json', scores)
    update_leaderboard('millionaire', session['user_id'],
                        session['name'], score)
    # Cộng XP vào tài khoản người dùng
    add_xp_to_user(session['user_id'], score // 1000)

def get_millionaire_leaderboard(top=10):
    scores = read_json('game_scores.json').get('scores', [])
    mill_scores = [s for s in scores if s['game'] == 'millionaire']
    
    # Lấy điểm cao nhất của mỗi người
    best = {}
    for s in mill_scores:
        uid = s['user_id']
        if uid not in best or s['score'] > best[uid]['score']:
            best[uid] = s
    
    return sorted(best.values(), key=lambda x: x['score'],
                  reverse=True)[:top]
```

---

## 📄 CẤU TRÚC `game_questions.json` — TRIỆU PHÚ

```json
{
  "millionaire": [
    {
      "id": "mq001",
      "grade": "6",
      "difficulty": "easy",
      "question": "CPU là viết tắt của cụm từ nào sau đây?",
      "options": [
        "Central Processing Unit",
        "Computer Power Unit",
        "Control Panel Unit",
        "Core Processor Unit"
      ],
      "correct_index": 0,
      "explanation": "CPU — Central Processing Unit — là bộ xử lý trung tâm, được ví như 'bộ não' của máy tính, thực hiện toàn bộ phép tính và lệnh điều khiển.",
      "topic": "Máy tính và mạng máy tính"
    },
    {
      "id": "mq002",
      "grade": "6",
      "difficulty": "easy",
      "question": "Đơn vị lưu trữ nhỏ nhất trong máy tính là gì?",
      "options": ["Byte", "Kilobyte", "Bit", "Megabyte"],
      "correct_index": 2,
      "explanation": "Bit (Binary Digit) là đơn vị lưu trữ nhỏ nhất, chỉ mang giá trị 0 hoặc 1. 8 bit = 1 Byte.",
      "topic": "Thông tin và dữ liệu"
    },
    {
      "id": "mq003",
      "grade": "6",
      "difficulty": "medium",
      "question": "Trong Windows, phím tắt nào dùng để sao chép (copy) một file?",
      "options": ["Ctrl + X", "Ctrl + V", "Ctrl + C", "Ctrl + Z"],
      "correct_index": 2,
      "explanation": "Ctrl + C = Copy (sao chép). Ctrl + X = Cut (cắt). Ctrl + V = Paste (dán). Ctrl + Z = Undo (hoàn tác).",
      "topic": "Thư mục và tệp"
    },
    {
      "id": "mq004",
      "grade": "7",
      "difficulty": "easy",
      "question": "HTTP là viết tắt của giao thức nào trong mạng Internet?",
      "options": [
        "HyperText Transfer Protocol",
        "High Transfer Text Process",
        "Home Tool Transfer Protocol",
        "HyperText Terminal Program"
      ],
      "correct_index": 0,
      "explanation": "HTTP — HyperText Transfer Protocol — là giao thức truyền tải siêu văn bản, nền tảng của việc truyền dữ liệu trên World Wide Web.",
      "topic": "Internet an toàn"
    },
    {
      "id": "mq005",
      "grade": "7",
      "difficulty": "medium",
      "question": "Trong Excel, hàm nào dùng để tính tổng các ô trong một vùng?",
      "options": ["=COUNT()", "=AVERAGE()", "=SUM()", "=MAX()"],
      "correct_index": 2,
      "explanation": "Hàm SUM() tính tổng các giá trị số. Ví dụ: =SUM(A1:A10) tính tổng từ ô A1 đến A10.",
      "topic": "Bảng tính điện tử"
    },
    {
      "id": "mq006",
      "grade": "8",
      "difficulty": "medium",
      "question": "Trong lập trình, cấu trúc lặp 'while' thực hiện lệnh khi nào?",
      "options": [
        "Khi điều kiện SAI",
        "Khi điều kiện ĐÚNG",
        "Chỉ đúng 1 lần",
        "Luôn luôn lặp vô tận"
      ],
      "correct_index": 1,
      "explanation": "Vòng lặp while lặp lại khối lệnh chừng nào điều kiện còn ĐÚNG (True). Khi điều kiện sai, vòng lặp dừng.",
      "topic": "Lập trình"
    },
    {
      "id": "mq007",
      "grade": "8",
      "difficulty": "hard",
      "question": "Độ phức tạp thời gian của thuật toán sắp xếp nổi bọt (Bubble Sort) trong trường hợp xấu nhất là bao nhiêu?",
      "options": ["O(n)", "O(n log n)", "O(n²)", "O(log n)"],
      "correct_index": 2,
      "explanation": "Bubble Sort có độ phức tạp O(n²) trong trường hợp xấu nhất vì phải so sánh n×(n-1)/2 cặp phần tử.",
      "topic": "Thuật toán"
    },
    {
      "id": "mq008",
      "grade": "9",
      "difficulty": "hard",
      "question": "Trong cơ sở dữ liệu quan hệ, khoá chính (Primary Key) có đặc điểm gì?",
      "options": [
        "Có thể trùng lặp và để trống",
        "Không trùng lặp nhưng có thể để trống",
        "Không trùng lặp và không để trống",
        "Có thể trùng lặp nhưng không để trống"
      ],
      "correct_index": 2,
      "explanation": "Primary Key phải UNIQUE (không trùng lặp) và NOT NULL (không được để trống), dùng để xác định duy nhất mỗi bản ghi trong bảng.",
      "topic": "Cơ sở dữ liệu"
    },
    {
      "id": "mq009",
      "grade": "9",
      "difficulty": "hard",
      "question": "Trong Python, cú pháp nào để định nghĩa một hàm?",
      "options": [
        "function ten_ham():",
        "def ten_ham():",
        "func ten_ham():",
        "define ten_ham():"
      ],
      "correct_index": 1,
      "explanation": "Python dùng từ khoá 'def' để định nghĩa hàm. Ví dụ: def tinh_tong(a, b): return a + b",
      "topic": "Python cơ bản"
    },
    {
      "id": "mq010",
      "grade": "all",
      "difficulty": "easy",
      "question": "Phần mở rộng '.docx' thường là định dạng file của phần mềm nào?",
      "options": ["Adobe Photoshop", "Microsoft Word", "Microsoft Excel", "VLC Media Player"],
      "correct_index": 1,
      "explanation": ".docx là định dạng văn bản của Microsoft Word từ phiên bản Office 2007 trở đi.",
      "topic": "Soạn thảo văn bản"
    }
  ]
}
```

> **Lưu ý:** Cần tạo đủ tối thiểu **60 câu hỏi** (20 dễ + 25 trung bình + 15 khó) trải đều các lớp để đảm bảo đủ 15 câu cho mỗi lượt chơi. File trên chỉ là mẫu 10 câu.

---

## 📄 GIAO DIỆN KẾT QUẢ TRIỆU PHÚ — `millionaire_result.html`

```
[ ANIMATION: confetti nếu điểm >= 1.000.000 ]
[ ANIMATION: firework SVG nếu thắng hoàn toàn ]

[ Icon 🏆 hoặc 💔 tuỳ kết quả ]
[ H1: "Chúc mừng! Bạn đã đạt..." HOẶC "Rất tiếc! Bạn dừng ở..." ]
[ ĐIỂM TO: 5.000.000 điểm — màu vàng gradient, font Orbitron ]
[ Câu đã đạt: 12 / 15 ]

[ XP nhận được: +5.000 XP — badge cyan nhỏ ]

[ So sánh với điểm cao nhất của bạn ]
[ BẢNG XẾP HẠNG TOP 5 mini ]

[ Nút: [🔄 Chơi lại] [🏠 Về Hub Game] [📚 Ôn tập lại bài] ]
```

---

---

# GAME 2: TRUY TÌM VIRUS MÁY TÍNH

---

## 📐 THIẾT KẾ GIAO DIỆN — VIRUS HUNTER

### Màn hình giới thiệu (`/games/virus`) — `virus.html`

**Phối màu:** Nền tối, viền đỏ neon, hiệu ứng scan line (CSS animation)

```
[ LOGO GAME: 🦠 VIRUS HUNTER ]
[ Subtitle: Bảo vệ máy tính — Tiêu diệt Virus! ]

[ Chọn cấp độ khó ]
  [🟢 Dễ: Lưới 6×6, 5 virus]
  [🟡 Trung bình: Lưới 8×8, 10 virus]
  [🔴 Khó: Lưới 10×10, 18 virus]

[ Hướng dẫn chơi — card có icon ]
  🖱 Click = Mở ô khám phá
  🚩 Shift+Click = Đặt cờ đánh dấu virus
  🔢 Số trên ô = Số virus xung quanh (như Minesweeper)
  📖 Đọc gợi ý kỹ thuật để suy luận vị trí virus

[ Thống kê cá nhân: Thắng: 3 | Thua: 1 | Tỷ lệ: 75% ]

[ 🚀 BẮT ĐẦU TRUY TÌM ]
```

---

### Màn chơi chính (`/games/virus/play`) — `virus_play.html`

**Bố cục:**
```
┌─────────────────────────────────────────────────────────┐
│  🦠 VIRUS HUNTER        [🏳 Bỏ cuộc]  [⏱ 02:35]       │
├────────────────────────────┬────────────────────────────┤
│                            │  📊 THÔNG SỐ              │
│   L Ư Ớ I  T R Ò  C H Ơ I  │  Virus còn: 5/5           │
│                            │  Ô đã mở: 12/31            │
│  [?][?][2][.][.][?]        │  Cờ đã đặt: 2              │
│  [?][3][.][.][1][?]        │                            │
│  [1][.][.][.][.][1]        │  🎮 ĐIỀU KHIỂN             │
│  [?][2][1][.][2][?]        │  Click: mở ô               │
│  [?][?][.][.][.][1]        │  Shift+Click: cắm cờ       │
│  [?][?][3][1][.][.]        │                            │
│                            │  📖 GỢI Ý KỸ THUẬT        │
│  [Ký hiệu màu sắc]        │  [Nội dung gợi ý động]     │
│  🟥=Virus 🟦=Số  ⬛=Ẩn    │                            │
└────────────────────────────┴────────────────────────────┘
```

**Màu sắc ô:**
| Trạng thái | Màu nền | Màu viền | Icon/Text |
|---|---|---|---|
| Ẩn (chưa mở) | `#162040` | `#1e3a6e` | `?` xám |
| Đặt cờ | `#2a1a00` | `#f59e0b` | 🚩 vàng |
| Mở — an toàn 0 | `#0d2a1a` | `#10b981` | trắng |
| Mở — số 1 | `#0d2a1a` | `#10b981` | `1` xanh lam |
| Mở — số 2 | `#0d2a1a` | `#10b981` | `2` xanh lá |
| Mở — số 3 | `#0d2a1a` | `#10b981` | `3` vàng |
| Mở — số 4+ | `#0d2a1a` | `#10b981` | số đỏ cam |
| Virus lộ ra | `#2a0d0d` | `#ef4444` | 🦠 + animation shake |
| Virus đã bắt | `#0d200d` | `#10b981` | ✅ xanh lá |

**Số màu theo giá trị (như Minesweeper chuẩn):**
- 1 → `#378ADD` (xanh lam)
- 2 → `#10b981` (xanh lá)
- 3 → `#ef4444` (đỏ)
- 4 → `#8b5cf6` (tím)
- 5+ → `#f59e0b` (cam đậm)

---

## 🔧 LOGIC BACKEND — VIRUS HUNTER

### Thuật toán tạo bản đồ
```python
def generate_virus_map(rows, cols, n_virus):
    """
    Tạo bản đồ lưới với virus được đặt ngẫu nhiên.
    Trả về: dict gồm virus_positions và hint_grid
    """
    total = rows * cols
    
    # Đặt virus ngẫu nhiên
    virus_positions = set(random.sample(range(total), n_virus))
    
    # Tính số virus xung quanh mỗi ô (như Minesweeper)
    hint_grid = []
    for i in range(total):
        if i in virus_positions:
            hint_grid.append(-1)  # -1 = virus
        else:
            row, col = divmod(i, cols)
            count = 0
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    if dr == 0 and dc == 0:
                        continue
                    nr, nc = row + dr, col + dc
                    if 0 <= nr < rows and 0 <= nc < cols:
                        ni = nr * cols + nc
                        if ni in virus_positions:
                            count += 1
            hint_grid.append(count)
    
    return {
        'rows': rows,
        'cols': cols,
        'n_virus': n_virus,
        'virus_positions': list(virus_positions),
        'hint_grid': hint_grid
    }
```

### Thuật toán mở ô tự động (Flood Fill)
```python
def flood_reveal(index, rows, cols, hint_grid, revealed):
    """
    Khi mở ô có số 0 (không có virus xung quanh),
    tự động mở rộng sang các ô kề cạnh (không kề góc).
    """
    if index in revealed:
        return revealed
    
    revealed.add(index)
    
    if hint_grid[index] == 0:
        row, col = divmod(index, cols)
        for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            nr, nc = row + dr, col + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                ni = nr * cols + nc
                if ni not in revealed and hint_grid[ni] != -1:
                    flood_reveal(ni, rows, cols, hint_grid, revealed)
    
    return revealed
```

### Route khởi tạo game
```python
@game_bp.route('/virus/play', methods=['GET'])
@login_required
def virus_play():
    difficulty = request.args.get('difficulty', 'easy')
    
    config = {
        'easy':   {'rows': 6,  'cols': 6,  'n_virus': 5},
        'medium': {'rows': 8,  'cols': 8,  'n_virus': 10},
        'hard':   {'rows': 10, 'cols': 10, 'n_virus': 18}
    }.get(difficulty, {'rows': 6, 'cols': 6, 'n_virus': 5})
    
    game_map = generate_virus_map(**config)
    
    # Lấy gợi ý kỹ thuật ngẫu nhiên
    clues = read_json('virus_maps.json').get('tech_clues', [])
    
    session['virus_map']        = game_map
    session['virus_revealed']   = []
    session['virus_flagged']    = []
    session['virus_difficulty'] = difficulty
    session['virus_start_time'] = datetime.now().isoformat()
    session['virus_id']         = str(uuid.uuid4())
    
    return render_template('games/virus_play.html',
        rows       = config['rows'],
        cols       = config['cols'],
        n_virus    = config['n_virus'],
        difficulty = difficulty,
        clues      = clues[:5]
    )
```

### Route mở ô (AJAX)
```python
@game_bp.route('/virus/reveal', methods=['POST'])
@login_required
def virus_reveal():
    data  = request.get_json()
    index = data.get('index')
    
    game_map   = session.get('virus_map', {})
    hint_grid  = game_map.get('hint_grid', [])
    virus_pos  = set(game_map.get('virus_positions', []))
    revealed   = set(session.get('virus_revealed', []))
    flagged    = set(session.get('virus_flagged', []))
    rows       = game_map.get('rows', 6)
    cols       = game_map.get('cols', 6)
    
    if index in flagged or index in revealed:
        return jsonify({'error': 'already processed'}), 400
    
    # Chạm phải virus → thua
    if index in virus_pos:
        session.pop('virus_map', None)
        save_virus_score(won=False)
        return jsonify({
            'hit_virus':      True,
            'virus_positions': list(virus_pos),
            'hint_grid':      hint_grid,
            'game_over':      True,
            'won':            False
        })
    
    # Mở ô an toàn — flood fill nếu là ô 0
    revealed = flood_reveal(index, rows, cols, hint_grid, revealed)
    session['virus_revealed'] = list(revealed)
    
    # Kiểm tra thắng: tất cả ô không phải virus đã được mở
    total_safe = rows * cols - len(virus_pos)
    won = len(revealed) == total_safe
    
    response = {
        'hit_virus':     False,
        'newly_revealed': list(revealed),
        'hint_grid':     hint_grid,
        'game_over':     won,
        'won':           won,
        'safe_remaining': total_safe - len(revealed)
    }
    
    if won:
        elapsed = calculate_elapsed(session.get('virus_start_time'))
        save_virus_score(won=True, elapsed=elapsed,
                         difficulty=session.get('virus_difficulty'))
        session.pop('virus_map', None)
    
    return jsonify(response)
```

### Route đặt/gỡ cờ (AJAX)
```python
@game_bp.route('/virus/flag', methods=['POST'])
@login_required
def virus_flag():
    data     = request.get_json()
    index    = data.get('index')
    revealed = set(session.get('virus_revealed', []))
    flagged  = set(session.get('virus_flagged', []))
    
    if index in revealed:
        return jsonify({'error': 'already revealed'}), 400
    
    if index in flagged:
        flagged.discard(index)
        action = 'unflagged'
    else:
        flagged.add(index)
        action = 'flagged'
    
    session['virus_flagged'] = list(flagged)
    
    virus_pos = set(session.get('virus_map', {}).get('virus_positions', []))
    # Kiểm tra xem đã đánh dấu đúng tất cả virus chưa
    all_correct = flagged == virus_pos
    
    return jsonify({
        'action':       action,
        'flag_count':   len(flagged),
        'all_correct':  all_correct
    })
```

### Hàm tiện ích Virus
```python
def calculate_elapsed(start_iso):
    if not start_iso:
        return 0
    start = datetime.fromisoformat(start_iso)
    return int((datetime.now() - start).total_seconds())

def save_virus_score(won, elapsed=0, difficulty='easy'):
    scores = read_json('game_scores.json')
    if 'scores' not in scores:
        scores['scores'] = []
    
    xp_reward = {'easy': 50, 'medium': 120, 'hard': 250}.get(difficulty, 50)
    
    scores['scores'].append({
        'id':         str(uuid.uuid4()),
        'user_id':    session['user_id'],
        'user_name':  session['name'],
        'game':       'virus',
        'won':        won,
        'difficulty': difficulty,
        'elapsed_s':  elapsed,
        'played_at':  datetime.now().isoformat()
    })
    
    write_json('game_scores.json', scores)
    
    if won:
        add_xp_to_user(session['user_id'], xp_reward)
        update_leaderboard('virus', session['user_id'],
                           session['name'], 1)

def get_virus_leaderboard(top=10):
    scores = read_json('game_scores.json').get('scores', [])
    virus_wins = [s for s in scores
                  if s['game'] == 'virus' and s.get('won')]
    
    # Đếm số lần thắng mỗi người
    win_count = {}
    for s in virus_wins:
        uid = s['user_id']
        if uid not in win_count:
            win_count[uid] = {
                'user_id':   uid,
                'user_name': s['user_name'],
                'wins':      0,
                'best_time': float('inf')
            }
        win_count[uid]['wins'] += 1
        if s.get('elapsed_s', 999) < win_count[uid]['best_time']:
            win_count[uid]['best_time'] = s['elapsed_s']
    
    return sorted(win_count.values(),
                  key=lambda x: (-x['wins'], x['best_time']))[:top]
```

---

## 📄 CẤU TRÚC `virus_maps.json`

```json
{
  "tech_clues": [
    {
      "id": "tc001",
      "trigger": "virus_found",
      "content": "Trojan Horse ẩn mình trong file .exe hợp lệ. Luôn download phần mềm từ nguồn chính thức!",
      "virus_type": "Trojan"
    },
    {
      "id": "tc002",
      "trigger": "virus_found",
      "content": "Worm lan truyền qua mạng, tự sao chép không cần người dùng can thiệp. Cập nhật hệ điều hành thường xuyên!",
      "virus_type": "Worm"
    },
    {
      "id": "tc003",
      "trigger": "virus_found",
      "content": "Ransomware mã hoá toàn bộ file và đòi tiền chuộc. Backup dữ liệu định kỳ là cách phòng tránh tốt nhất!",
      "virus_type": "Ransomware"
    },
    {
      "id": "tc004",
      "trigger": "virus_found",
      "content": "Spyware theo dõi hoạt động bàn phím và gửi thông tin đến hacker. Không dùng WiFi công cộng để giao dịch quan trọng!",
      "virus_type": "Spyware"
    },
    {
      "id": "tc005",
      "trigger": "virus_found",
      "content": "Adware hiển thị quảng cáo liên tục và làm chậm máy. Cài đặt Ad Blocker và tránh click popup lạ!",
      "virus_type": "Adware"
    },
    {
      "id": "tc006",
      "trigger": "safe_area",
      "content": "Phần mềm diệt virus (Antivirus) dùng 3 phương pháp: Signature-based (chữ ký), Heuristic (hành vi), và Sandbox (môi trường cách ly)."
    },
    {
      "id": "tc007",
      "trigger": "safe_area",
      "content": "Tường lửa (Firewall) kiểm soát lưu lượng mạng vào/ra theo các quy tắc cho phép hoặc chặn từng cổng (port) và địa chỉ IP."
    },
    {
      "id": "tc008",
      "trigger": "safe_area",
      "content": "HTTPS (HTTP Secure) mã hoá dữ liệu bằng SSL/TLS. Kiểm tra ổ khoá 🔒 trên thanh địa chỉ trước khi nhập mật khẩu!"
    },
    {
      "id": "tc009",
      "trigger": "number_hint",
      "content": "Con số trên ô cho biết có bao nhiêu ô ViRUS liền kề (8 hướng). Đây là nguyên lý tương tự cách Antivirus đếm 'hành vi đáng ngờ' xung quanh một tiến trình."
    },
    {
      "id": "tc010",
      "trigger": "win",
      "content": "Xuất sắc! Bạn đã loại bỏ toàn bộ virus. Trong thực tế, chuyên gia An ninh mạng dùng kỹ năng suy luận tương tự để phân tích mã độc (malware analysis)."
    }
  ]
}
```

---

## 📄 GIAO DIỆN KẾT QUẢ VIRUS — `virus_result.html`

```
[ Thắng: Animation: Shield xanh lá bung ra, chữ "VIRUS ĐÃ BỊ TIÊU DIỆT!" ]
[ Thua:  Animation: Màn hình đỏ flash, chữ "MÁY TÍNH BỊ NHIỄM VIRUS!" ]

[ Thời gian hoàn thành: 02:35 (nếu thắng) ]
[ Độ khó: Trung bình | Số virus: 10/10 ]

[ KIẾN THỨC ĐÃ HỌC HÔM NAY — card list ]
  - Loại virus gặp: Trojan, Worm, Adware
  - Cách phòng tránh tương ứng

[ XP nhận được: +120 XP (nếu thắng) ]

[ BẢNG XẾP HẠNG TOP 5 Virus Hunter ]

[ Nút: [🔄 Chơi lại] [⬆ Khó hơn] [🏠 Về Hub] [📚 Học về Bảo mật] ]
```

---

## 🏆 HỆ THỐNG XP & HUY HIỆU GAME

### Điểm XP nhận được
| Hành động | XP |
|---|---|
| Hoàn thành Triệu phú (bất kỳ điểm) | `điểm / 1000` XP |
| Thắng Triệu phú 10.000.000 | +500 XP bonus |
| Thắng Virus Easy | +50 XP |
| Thắng Virus Medium | +120 XP |
| Thắng Virus Hard | +250 XP |
| Chơi game lần đầu | +20 XP |

### Huy hiệu (Badges) mở khoá
```json
[
  {"id": "first_game",    "name": "Người chơi mới",     "condition": "Chơi game lần đầu"},
  {"id": "millionaire",   "name": "Triệu phú Tin học",   "condition": "Đạt 1.000.000 điểm Triệu phú"},
  {"id": "billionaire",   "name": "Tỷ phú Tin học",      "condition": "Đạt 10.000.000 điểm Triệu phú"},
  {"id": "virus_hunter",  "name": "Thợ săn Virus",       "condition": "Thắng Virus Hunter lần đầu"},
  {"id": "virus_master",  "name": "Chuyên gia Bảo mật",  "condition": "Thắng Virus Hard 3 lần"},
  {"id": "game_addict",   "name": "Game thủ chuyên nghiệp","condition": "Chơi tổng cộng 50 lượt"},
  {"id": "no_lifeline",   "name": "Không cần trợ giúp",  "condition": "Thắng Triệu phú không dùng quyền nào"},
  {"id": "speed_hunter",  "name": "Diệt Virus tốc độ",   "condition": "Thắng Virus Medium trong dưới 60 giây"}
]
```

### Hàm cộng XP và kiểm tra huy hiệu
```python
def add_xp_to_user(user_id, xp_amount):
    users = read_json('users.json')
    for user in users.get('users', []):
        if user['id'] == user_id:
            user['points'] = user.get('points', 0) + xp_amount
            check_and_award_badges(user, users)
            break
    write_json('users.json', users)

def check_and_award_badges(user, users_data):
    scores = read_json('game_scores.json').get('scores', [])
    uid    = user['id']
    badges = user.get('badges', [])
    
    user_scores = [s for s in scores if s['user_id'] == uid]
    mill_scores = [s for s in user_scores if s['game'] == 'millionaire']
    virus_wins  = [s for s in user_scores if s['game'] == 'virus' and s.get('won')]
    
    if len(user_scores) >= 1 and 'first_game' not in badges:
        badges.append('first_game')
    
    if any(s['score'] >= 1_000_000 for s in mill_scores) and 'millionaire' not in badges:
        badges.append('millionaire')
    
    if any(s['score'] >= 10_000_000 for s in mill_scores) and 'billionaire' not in badges:
        badges.append('billionaire')
    
    if len(virus_wins) >= 1 and 'virus_hunter' not in badges:
        badges.append('virus_hunter')
    
    hard_wins = [s for s in virus_wins if s.get('difficulty') == 'hard']
    if len(hard_wins) >= 3 and 'virus_master' not in badges:
        badges.append('virus_master')
    
    if len(user_scores) >= 50 and 'game_addict' not in badges:
        badges.append('game_addict')
    
    user['badges'] = badges
```

---

## 🗺️ SƠ ĐỒ LUỒNG HOÀN CHỈNH

```
GAME HUB (/games/)
    │
    ├──► TRIỆU PHÚ
    │        │
    │        ├── GET /games/millionaire          → Chọn cấp độ, xem luật
    │        ├── GET /games/millionaire/play     → Tạo session, render câu 1
    │        ├── POST /games/millionaire/answer  → [AJAX] Kiểm tra đáp án, next câu
    │        ├── POST /games/millionaire/lifeline→ [AJAX] Dùng quyền trợ giúp
    │        └── GET /games/millionaire/result   → Kết quả, lưu điểm, XP
    │
    ├──► VIRUS HUNTER
    │        │
    │        ├── GET /games/virus                → Chọn độ khó, xem hướng dẫn
    │        ├── GET /games/virus/play           → Tạo bản đồ, lưu session
    │        ├── POST /games/virus/reveal        → [AJAX] Mở ô, flood fill, kiểm tra thắng/thua
    │        ├── POST /games/virus/flag          → [AJAX] Đặt/gỡ cờ
    │        └── GET /games/virus/result         → Kết quả, kiến thức học được, XP
    │
    └──► LEADERBOARD (/games/leaderboard)
             ├── Tab: Triệu phú (top điểm cao)
             ├── Tab: Virus Hunter (top số lần thắng)
             └── Tab: Tổng hợp XP (top XP từ game)
```

---

## ✅ CHECKLIST TRIỂN KHAI GAME MODULE

- [ ] Tạo `game.py` blueprint với tất cả routes
- [ ] Tạo `data/game_questions.json` — tối thiểu 60 câu hỏi
- [ ] Tạo `data/virus_maps.json` — tối thiểu 10 gợi ý kỹ thuật
- [ ] Tạo `data/game_scores.json` — file rỗng `{"scores": []}`
- [ ] Tạo `data/game_leaderboard.json` — file rỗng `{"millionaire": [], "virus": []}`
- [ ] Template `hub.html` — trang chọn game, leaderboard mini
- [ ] Template `millionaire.html` — màn intro + chọn cấp độ
- [ ] Template `millionaire_play.html` — màn chơi, AJAX JS xử lý toàn bộ
- [ ] Template `millionaire_result.html` — kết quả, confetti nếu điểm cao
- [ ] Template `virus.html` — màn intro + chọn độ khó
- [ ] Template `virus_play.html` — lưới game, AJAX JS, bộ đếm thời gian
- [ ] Template `virus_result.html` — kết quả, danh sách kiến thức học được
- [ ] Template `leaderboard.html` — bảng xếp hạng đầy đủ 3 tab
- [ ] Hàm `add_xp_to_user()` và `check_and_award_badges()` trong `utils.py`
- [ ] Hàm `update_leaderboard()` cập nhật `game_leaderboard.json`
- [ ] Thêm link **Game** vào navbar chính và dashboard học sinh
- [ ] Giáo viên có thể CRUD câu hỏi game tại `/teacher/game_questions`
- [ ] Test flood fill edge cases (góc lưới, biên lưới)
- [ ] Test session timeout — nếu session hết thì redirect về intro game
- [ ] Mobile responsive: lưới virus co lại trên điện thoại
