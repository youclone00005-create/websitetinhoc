# 🚀 MASTER PROMPT — XÂY DỰNG WEBSITE HỌC TẬP TIN HỌC THCS
> Dùng prompt này nguyên vẹn để AI code toàn bộ hệ thống.

---

## 📌 TỔNG QUAN DỰ ÁN

Xây dựng website học tập môn Tin học THCS hoàn chỉnh với:
- **Framework:** Python + Flask
- **Lưu trữ dữ liệu:** JSON file (không dùng SQL/database)
- **Ngôn ngữ:** Python 3.10+
- **Template engine:** Jinja2 (Flask mặc định)
- **CSS framework:** Tailwind CSS (CDN) + custom CSS
- **Font:** Google Fonts — "Orbitron" (heading/logo) + "Nunito" (body text)
- **Icons:** Font Awesome 6 (CDN)
- **2 vai trò:** Học sinh (`student`) và Giáo viên (`teacher`)

---

## 🗂️ CẤU TRÚC THƯ MỤC DỰ ÁN

```
tinhoc_thcs/
│
├── app.py                        # Flask app chính
├── auth.py                       # Blueprint xác thực
├── student.py                    # Blueprint học sinh
├── teacher.py                    # Blueprint giáo viên
├── utils.py                      # Hàm tiện ích đọc/ghi JSON
│
├── data/                         # Toàn bộ dữ liệu JSON
│   ├── users.json                # Tài khoản người dùng
│   ├── lessons.json              # Bài học theo lớp
│   ├── quizzes.json              # Câu hỏi trắc nghiệm
│   ├── progress.json             # Tiến độ học sinh
│   ├── documents.json            # Kho tài liệu
│   ├── lab_submissions.json      # Bài nộp phòng Lab
│   ├── contest_problems.json     # Bài tập lập trình thi đấu
│   ├── contest_submissions.json  # Bài nộp thi đấu
│   └── career_quiz.json          # Câu hỏi trắc nghiệm nghề nghiệp
│
├── static/
│   ├── css/
│   │   └── style.css             # CSS tuỳ chỉnh toàn bộ
│   ├── js/
│   │   └── main.js               # JS tương tác chung
│   └── img/                      # Hình ảnh tĩnh
│
└── templates/
    ├── base.html                 # Layout gốc (navbar + footer)
    ├── landing.html              # Landing page
    ├── auth/
    │   ├── login.html
    │   └── register.html
    ├── student/
    │   ├── dashboard.html
    │   ├── lessons.html
    │   ├── lesson_detail.html
    │   ├── quiz.html
    │   ├── documents.html
    │   ├── lab.html
    │   ├── lab_scratch.html
    │   ├── lab_python.html
    │   ├── lab_html.html
    │   ├── contest.html
    │   ├── contest_detail.html
    │   ├── career.html
    │   └── profile.html
    └── teacher/
        ├── dashboard.html
        ├── manage_lessons.html
        ├── manage_documents.html
        ├── manage_students.html
        ├── grade_lab.html
        └── reports.html
```

---

## 🎨 THIẾT KẾ GIAO DIỆN — "CYBER ACADEMY"

### Bảng màu (khai báo trong :root CSS)
```css
:root {
  --bg-primary:    #070b14;   /* Nền chính — tối navy đen */
  --bg-card:       #0f1729;   /* Card, panel */
  --bg-surface:    #162040;   /* Surface nổi */
  --border-glow:   #1e3a6e;   /* Viền tối */
  --accent-cyan:   #00d4ff;   /* Neon cyan — CTA chính */
  --accent-purple: #8b5cf6;   /* Tím điện — badge, tag */
  --accent-green:  #10b981;   /* Xanh lá — thành công */
  --accent-orange: #f59e0b;   /* Cam — cảnh báo, điểm */
  --accent-pink:   #ec4899;   /* Hồng — hướng nghiệp */
  --text-primary:  #e2e8f0;   /* Chữ trắng mềm */
  --text-muted:    #64748b;   /* Chữ phụ */
  --glow-cyan:     0 0 20px rgba(0,212,255,0.4);
  --glow-purple:   0 0 20px rgba(139,92,246,0.4);
}
```

### Phong cách chung
- **Nền:** Gradient mesh tối `#070b14` → `#0f1729`, thêm SVG noise texture overlay opacity 0.03
- **Card:** `background: var(--bg-card)`, `border: 1px solid var(--border-glow)`, `border-radius: 16px`, hover thêm `box-shadow: var(--glow-cyan)`
- **Button chính:** gradient `#00d4ff → #8b5cf6`, chữ đen đậm, `border-radius: 50px`, hover scale 1.05 + glow
- **Button phụ:** transparent + border cyan, hover fill
- **Heading:** font "Orbitron", uppercase, letter-spacing rộng
- **Body:** font "Nunito", size 15px, line-height 1.7
- **Hiệu ứng:** Tất cả transition 0.3s ease; card hover translateY(-4px); neon glow pulse animation trên logo

### Navbar (base.html — dùng cho tất cả trang sau đăng nhập)
```
[Logo PIXEL EDU ⚡] [Trang chủ] [Bài học] [Tài liệu] [Phòng Lab] [Thi đấu] [Hướng nghiệp] ... [Avatar + Tên] [Đăng xuất]
```
- Nền: `rgba(7,11,20,0.95)`, blur backdrop-filter
- Logo: "PIXEL" màu cyan + "EDU" màu tím, font Orbitron
- Nav items: chữ trắng, hover underline neon cyan animation từ trái sang phải
- Active page: border-bottom 2px cyan + chữ cyan
- Avatar: hình tròn gradient cyan-purple, hiển thị chữ cái đầu tên
- Sticky top, z-index cao

### Footer
- 3 cột: Logo + mô tả | Liên kết nhanh | Thông tin liên hệ
- Nền `#070b14`, border-top 1px `var(--border-glow)`
- Chữ muted, link hover cyan

---

## 📄 TRANG 0: LANDING PAGE

**Concept:** "Cổng vào vũ trụ công nghệ" — Không gian vũ trụ tối với các hạt sao bay, lưới kỹ thuật số.

### Section 1 — Hero (full viewport height)
- **Nền:** Canvas JS vẽ các particle/star nhỏ trôi nổi (màu cyan + purple opacity thấp)
- **Bên trái (60%):**
  - Badge nhỏ: `✦ NỀN TẢNG HỌC TẬP #1 VIỆT NAM` — viền cyan, chữ cyan, nền trong suốt
  - H1 to: `Chinh phục Tin học` (Orbitron, 56px, chữ trắng) + dòng 2: `THCS cùng PIXEL EDU` (gradient text cyan→purple)
  - Mô tả 2 dòng: font Nunito, chữ muted
  - 2 nút: `[🚀 Bắt đầu học — gradient]` `[▶ Xem giới thiệu — outline]`
  - 3 số thống kê nhỏ inline: `1,200+ Bài học` | `4,500+ Học sinh` | `98% Hài lòng`
- **Bên phải (40%):** Mockup 3D-ish của giao diện dashboard nổi, có viền glow, rotate nhẹ CSS animation

### Section 2 — Thống kê nổi bật (Stats bar)
- Nền `var(--bg-surface)`, 4 số lớn ngang hàng:
  - 🎓 `320` Bài học | 📁 `1,200` Tài liệu | 🧪 `85` Bài Lab | 🏆 `200` Bài thi đấu
- Số đếm từ 0 lên khi scroll vào (JS IntersectionObserver + counter animation)
- Mỗi số có icon gradient + label nhỏ bên dưới

### Section 3 — 5 Tính năng nổi bật (Feature Cards)
- Grid 3 cột (responsive 2→1 col mobile), 5 card xen kẽ kích thước
- Mỗi card: icon lớn (emoji/SVG) + màu gradient riêng + tiêu đề + mô tả ngắn
  - 📚 **Học tập & Trắc nghiệm** — gradient xanh lá
  - 📁 **Kho Tài Liệu** — gradient cyan
  - 🧪 **Phòng Lab** — gradient tím
  - ⚔️ **Lập trình Thi đấu** — gradient cam
  - 🧭 **Hướng nghiệp CNTT** — gradient hồng
- Hover: card nổi lên, viền glow màu tương ứng

### Section 4 — Lớp học (Tabs)
- 4 tabs: Lớp 6 | Lớp 7 | Lớp 8 | Lớp 9
- Mỗi tab: danh sách chủ đề dạng pill badge, màu accent khác nhau mỗi lớp
- Tab active: nền cyan, tab khác: outline

### Section 5 — Testimonials / Top học sinh
- 3 card học sinh nổi bật: avatar gradient, tên, lớp, điểm số, nhận xét ngắn
- Nền card glassmorphism: `background: rgba(255,255,255,0.05)`, `backdrop-filter: blur(10px)`

### Section 6 — CTA cuối trang
- Nền gradient mesh đậm, H2 to: "Sẵn sàng khởi động chưa?"
- 2 nút to: `[Đăng ký học sinh]` `[Đăng ký giáo viên]`

---

## 📄 TRANG 1: ĐĂNG KÝ & ĐĂNG NHẬP

### Login (`/auth/login`)
- Layout: 2 cột — Trái: minh họa SVG animated (hình nhân vật học sinh ngồi trước máy tính, star particle nền) | Phải: form
- Form trắng trên nền card tối:
  - Logo nhỏ centered
  - H2: "Chào mừng trở lại 👋"
  - Input: Email, Password (toggle show/hide)
  - Dropdown: Vai trò (Học sinh / Giáo viên)
  - Button: gradient full-width "Đăng nhập"
  - Link: "Chưa có tài khoản? Đăng ký ngay"
- Hiệu ứng: input focus thêm border glow cyan, label float animation

### Register (`/auth/register`)
- Tương tự login layout
- Form thêm: Họ tên, Lớp (nếu là học sinh: dropdown 6/7/8/9), Tên lớp (giáo viên)
- H2: "Tạo tài khoản mới ✨"
- Validation JS real-time: password strength bar, email format check
- Submit: POST → lưu vào `data/users.json` với bcrypt hash password

### Cấu trúc `users.json`
```json
{
  "users": [
    {
      "id": "u001",
      "name": "Nguyễn Văn An",
      "email": "an@example.com",
      "password_hash": "...",
      "role": "student",
      "grade": "6",
      "class_name": "6A1",
      "avatar_color": "#00d4ff",
      "created_at": "2024-01-01",
      "points": 350,
      "badges": ["first_lesson", "quiz_master"]
    },
    {
      "id": "t001",
      "name": "Trần Thị Bình",
      "email": "binh@example.com",
      "password_hash": "...",
      "role": "teacher",
      "subject": "Tin học",
      "created_at": "2024-01-01"
    }
  ]
}
```

---

## 📄 TRANG 2: DASHBOARD

### Dashboard Học sinh (`/student/dashboard`)
**Layout:** Sidebar trái cố định + nội dung chính phải

**Sidebar (220px, nền bg-card, border-right glow):**
- Avatar + tên + lớp + điểm XP (thanh tiến độ nhỏ)
- Menu: Dashboard | Bài học | Tài liệu | Phòng Lab | Thi đấu | Hướng nghiệp | Hồ sơ
- Icon Font Awesome cho mỗi mục
- Active item: nền gradient cyan→purple, border-left 3px cyan

**Nội dung chính:**
- Hàng 1: 4 stat card nhỏ ngang (grid 4 cột)
  - 📚 Bài đã học / Tổng bài
  - ✅ Trắc nghiệm hoàn thành
  - 🧪 Lab đã nộp
  - 🏆 Điểm thi đấu
  - Mỗi card: icon lớn gradient, số to, label nhỏ, mini progress bar
- Hàng 2: 2 cột
  - **Tiến độ theo lớp** (progress bar cho từng chủ đề của lớp hiện tại)
  - **Hoạt động gần đây** (timeline list: bài vừa học, trắc nghiệm vừa làm)
- Hàng 3: **Bảng xếp hạng top 5 lớp** (mini leaderboard với rank badge)
- Hàng 4: **Bài học được gợi ý tiếp theo** (3 card ngang, nút "Học ngay →")

### Dashboard Giáo viên (`/teacher/dashboard`)
**Layout:** Same sidebar + content

**Sidebar giáo viên:** Tổng quan | Quản lý bài học | Quản lý tài liệu | Phòng Lab | Học sinh | Báo cáo

**Nội dung:**
- Hàng 1: 4 stat card: Tổng học sinh | Bài Lab chờ chấm | Trắc nghiệm đã hoàn thành | Tài liệu đã đăng
- Hàng 2: Bảng danh sách học sinh (có tên, lớp, % hoàn thành, điểm TB, nút "Xem chi tiết")
- Hàng 3: Biểu đồ tiến độ (dùng Chart.js CDN — bar chart so sánh các lớp, line chart tiến độ theo tuần)
- Hàng 4: Danh sách bài Lab chờ chấm (quick action panel)

---

## 📄 TRANG 3: BÀI HỌC & TRẮC NGHIỆM

### Trang danh sách bài học (`/student/lessons`)
**Layout:** Breadcrumb > Tabs lớp > Grid card

- **Tabs lớp:** [Lớp 6] [Lớp 7] [Lớp 8] [Lớp 9] — tab active nền gradient
- **Phối màu theo lớp:**
  - Lớp 6: accent cyan `#00d4ff`
  - Lớp 7: accent green `#10b981`
  - Lớp 8: accent orange `#f59e0b`
  - Lớp 9: accent purple `#8b5cf6`
- **Grid card** 3 cột:
  - Mỗi card: icon chủ đề to (emoji), tên chủ đề, số bài con, progress bar % đã học, tag lớp màu tương ứng, nút "Vào học →"
  - Card đã hoàn thành: thêm badge ✅ góc trên phải, border green
  - Hover: translateY(-6px) + box-shadow glow màu lớp

### Trang chi tiết bài học (`/student/lesson/<id>`)
**Layout:** 70% nội dung + 30% sidebar

**Sidebar phải (sticky):**
- Mục lục bài học (numbered list, click scroll đến section)
- Tiến độ bài học (circle progress %)
- Nút "Làm trắc nghiệm" (disabled nếu chưa đọc hết)

**Nội dung chính:**
- Breadcrumb: Bài học > Lớp X > Tên chủ đề > Tên bài
- H1 to, tag lớp, ngày cập nhật
- **Phần lý thuyết:** Typography đẹp, paragraph cách dòng rộng, highlight box cho lưu ý quan trọng (border-left 4px cyan, nền tối hơn)
- **Hình ảnh minh họa:** Bo tròn, caption, border glow nhẹ
- **Video YouTube:** Responsive iframe embed, overlay thumbnail trước khi play
- Nút điều hướng cuối: `[← Bài trước]` `[Bài tiếp theo →]`

### Trắc nghiệm (`/student/quiz/<lesson_id>`)
**Layout:** Centered card, max-width 700px

- Header: tên bài + đếm thời gian (60s/câu, JS countdown, bar đỏ dần)
- Progress bar câu hỏi: "Câu 3/10"
- Card câu hỏi: H3 đậm + 4 lựa chọn dạng radio card (click chọn, highlight cyan)
- Nút "Câu tiếp theo →" (disabled cho đến khi chọn đáp án)
- Kết quả cuối: animation confetti (canvas-confetti CDN nếu đúng ≥ 80%), điểm to, phân tích đúng/sai từng câu, nút "Làm lại" + "Tiếp tục học"

### Cấu trúc `lessons.json`
```json
{
  "lessons": [
    {
      "id": "l001",
      "grade": "6",
      "topic": "Thông tin và dữ liệu",
      "title": "Thông tin trong máy tính",
      "theory": "Nội dung HTML...",
      "images": ["img/l001_1.jpg"],
      "video_url": "https://youtube.com/embed/xxx",
      "order": 1,
      "quiz_id": "q001"
    }
  ]
}
```

### Cấu trúc `quizzes.json`
```json
{
  "quizzes": [
    {
      "id": "q001",
      "lesson_id": "l001",
      "questions": [
        {
          "id": "q001_1",
          "question": "Thông tin là gì?",
          "options": ["A. Dữ liệu thô", "B. Hiểu biết có ý nghĩa", "C. Số nhị phân", "D. File máy tính"],
          "answer": "B",
          "explanation": "Thông tin là..."
        }
      ]
    }
  ]
}
```

---

## 📄 TRANG 4: KHO TÀI LIỆU

### Trang tài liệu (`/student/documents`)
**Layout:** Sidebar bộ lọc trái (250px) + grid tài liệu phải

**Sidebar bộ lọc:**
- Bộ lọc lớp: checkbox (Lớp 6/7/8/9) với màu tương ứng
- Bộ lọc loại: PDF | Video | Link Google Drive | Bộ đề
- Thanh tìm kiếm: input search với icon kính lúp cyan
- Nút "Xóa bộ lọc"

**Grid tài liệu (3 cột → 2 → 1):**
- Mỗi card tài liệu:
  - Icon type to: 📄 PDF (đỏ) | 🎬 Video (đỏ YouTube) | 🔗 Drive (xanh lá) | 📝 Đề thi (cam)
  - Tên tài liệu (truncate 2 dòng)
  - Tag lớp (màu lớp tương ứng)
  - Mô tả ngắn
  - Metadata: ngày đăng, tác giả
  - Nút: "Xem tài liệu →" (mở tab mới)
- Hover: border glow màu theo loại tài liệu

**Giáo viên thêm tài liệu:** Modal form (tên, link URL, lớp, loại, mô tả) → lưu `documents.json`

### Cấu trúc `documents.json`
```json
{
  "documents": [
    {
      "id": "d001",
      "title": "Sách giáo khoa Tin học 6",
      "type": "pdf",
      "url": "https://drive.google.com/...",
      "grade": "6",
      "description": "SGK chính thức Bộ GD&ĐT",
      "uploaded_by": "t001",
      "created_at": "2024-01-01"
    }
  ]
}
```

---

## 📄 TRANG 5: PHÒNG LAB THỰC HÀNH

### Trang chọn Lab (`/student/lab`)
**Layout:** Hero nhỏ + Grid 5 card Lab lớn

- **Hero:** Tiêu đề "🧪 Phòng Lab Thực Hành" + mô tả 1 dòng + badge "Thực hành trực tiếp"
- **Grid 5 card Lab** (2-3 cột, mỗi card cao và đẹp):
  - **Lab Máy tính cơ bản** — icon 🖥️ — gradient nền `#1a3a4a → #0f1729` — accent cyan
  - **Lab Internet** — icon 🌐 — gradient nền `#1a2a3a → #0f1729` — accent blue
  - **Lab Scratch** — icon 🐱 — gradient nền `#2a1a3a → #0f1729` — accent purple
  - **Lab Python** — icon 🐍 — gradient nền `#1a2a1a → #0f1729` — accent green
  - **Lab HTML** — icon 🌈 — gradient nền `#3a1a1a → #0f1729` — accent orange
  - Mỗi card: icon to 64px, tên Lab, mô tả, badge trạng thái (Chưa bắt đầu / Đang học / Hoàn thành), nút "Vào Lab"
  - Hoàn thành: badge ✅ + border green

### Lab Scratch (`/student/lab/scratch`)
**Layout:** Sidebar hướng dẫn trái (300px) + iframe phải

- **Sidebar:** Mục tiêu bài | Hướng dẫn từng bước (accordion) | Bài tập (checklist) | Nút "Nộp bài"
- **Iframe:** `https://turbowarp.org/embed` — chiều cao 600px, border radius, shadow
- **Nộp bài:** Modal nhập link dự án Scratch + screenshot + mô tả → lưu `lab_submissions.json`

### Lab Python (`/student/lab/python`)
**Layout:** Split 50/50

- **Trái:** Code editor (textarea styled monospace, nền `#0d1117`, chữ `#e6edf3`, line numbers CSS, font Fira Code/Courier) + dropdown chọn bài tập + Nút "▶ Chạy"
- **Phải:** Output terminal (nền đen, chữ xanh lá, font mono) + hướng dẫn bài tập accordion bên dưới
- **Thực thi:** POST `/api/run_python` → Flask chạy `subprocess` với timeout 5s + sandbox (restrict imports)
- **Bài tập:** Hiện đề bài dạng card trên cùng, có input mẫu, output mong đợi
- Nút "Nộp bài" → lưu code vào `lab_submissions.json`

### Lab HTML (`/student/lab/html`)
**Layout:** Split editor + preview

- **Trái:** Textarea HTML editor (styled như Python lab) + toolbar nhỏ (Bold/Italic/Link buttons tự chèn tag)
- **Phải:** iframe live preview (cập nhật khi nhấn "▶ Xem kết quả" hoặc Ctrl+Enter)
- Bài tập giao sẵn: ví dụ "Tạo trang giới thiệu bản thân với 3 phần: tiêu đề, hình ảnh, đoạn văn"
- Nút "Nộp bài" → lưu HTML vào `lab_submissions.json`

### Lab Máy tính cơ bản
- Hiển thị các card kiến thức interactive (click mở expand):
  - Các bộ phận máy tính (hình ảnh + mô tả)
  - Quản lý tệp và thư mục (hướng dẫn step-by-step với screenshot)
  - Bài tập trắc nghiệm nhỏ cuối mỗi phần

### Lab Internet
- 4 thẻ lớn: Google | Gmail | YouTube | Google Drive
- Mỗi thẻ: logo + tên + accordion (Giới thiệu | Hướng dẫn | Bài tập)
- Bài tập: câu hỏi ngắn hoặc checklist task

### Cấu trúc `lab_submissions.json`
```json
{
  "submissions": [
    {
      "id": "ls001",
      "student_id": "u001",
      "lab_type": "python",
      "exercise_id": "py_loop_01",
      "code": "for i in range(5):\n    print(i)",
      "submitted_at": "2024-01-15T10:30:00",
      "status": "submitted",
      "teacher_comment": "",
      "score": null
    }
  ]
}
```

---

## 📄 TRANG 6: LẬP TRÌNH THI ĐẤU

### Trang danh sách bài tập (`/student/contest`)
**Layout:** Header leaderboard mini + bộ lọc + grid bài tập

- **Header:** Banner gradient cam-đỏ, tiêu đề "⚔️ Đấu trường Lập trình" + subtitle + stats nhanh
- **Bộ lọc hàng ngang:** [Tất cả | Dễ | Trung bình | Khó] — tab pill + [Tìm kiếm] + [Ngôn ngữ: C++/Python]
- **Grid bài tập (2 cột):**
  - Mỗi card: số thứ tự, tên bài, độ khó badge (Dễ=xanh / TB=cam / Khó=đỏ), tag chủ đề, số lần AC / tổng nộp, trạng thái cá nhân (Chưa làm / ✅ AC / ❌ WA)
  - Hover: border glow cam

**Mini Leaderboard sidebar (hoặc tab riêng):**
- Top 10 học sinh: rank badge (🥇🥈🥉 + số), avatar, tên, điểm, số bài AC
- Lọc theo lớp

### Trang chi tiết bài tập + nộp bài (`/student/contest/<id>`)
**Layout:** 60% đề bài + 40% editor

- **Đề bài (trái):** Tên bài + độ khó badge + mô tả HTML + bảng Input/Output + ví dụ test case (card nền đậm hơn, font mono)
- **Editor (phải):**
  - Dropdown chọn ngôn ngữ (C++/Python)
  - Textarea code editor (styled, font Fira Code)
  - Nút "▶ Test với ví dụ" + "📤 Nộp bài"
  - Kết quả test: badge AC (xanh) / WA (đỏ) / TLE (cam) + output so sánh
- **Lịch sử nộp bài:** Table nhỏ dưới editor (thời gian, ngôn ngữ, kết quả, điểm)

### Cấu trúc `contest_problems.json`
```json
{
  "problems": [
    {
      "id": "p001",
      "title": "Tổng hai số",
      "difficulty": "easy",
      "description": "Nhập 2 số nguyên a, b. In ra tổng a+b.",
      "input_format": "Một dòng chứa 2 số nguyên a, b (-1000 ≤ a,b ≤ 1000)",
      "output_format": "In ra tổng a+b",
      "examples": [{"input": "3 5", "output": "8"}],
      "test_cases": [{"input": "3 5", "output": "8"}, {"input": "-1 1", "output": "0"}],
      "tags": ["toán học", "cơ bản"],
      "points": 10
    }
  ]
}
```

---

## 📄 TRANG 7: HƯỚNG NGHIỆP CNTT

### Layout tổng thể (`/student/career`)
- **Hero section:** Nền gradient hồng-tím, tiêu đề "🧭 Khám phá Nghề nghiệp CNTT", mô tả + nút "Làm trắc nghiệm nghề nghiệp"

- **Section 1 — Danh mục nghề (Grid 4 cột):**
  - 4 nhóm ngành, mỗi nhóm là card lớn accordion:
    - 💻 **Lập trình phần mềm** (Web Dev, Mobile Dev, Software Engineer) — gradient cyan
    - 🤖 **Trí tuệ nhân tạo** (AI Engineer, ML Engineer) — gradient purple
    - 🔒 **An ninh mạng** (Cyber Security, SOC Analyst) — gradient đỏ-cam
    - 📊 **Dữ liệu & Thiết kế** (Data Analyst, Data Scientist, UI/UX Designer) — gradient xanh-hồng
  - Click mở expand: danh sách nghề cụ thể → click vào nghề mở modal chi tiết

- **Modal chi tiết nghề:**
  - Tên nghề, mức lương TB (fake data hấp dẫn), mô tả công việc
  - Kỹ năng cần học (tag badge), con đường học tập (timeline)
  - Các môn học THCS liên quan (link đến bài học tương ứng)

- **Section 2 — Trắc nghiệm nghề nghiệp:**
  - Card lớn centered: "Bạn phù hợp với nghề gì?" + mô tả
  - Nút "Bắt đầu trắc nghiệm →" → chuyển trang quiz

- **Trang trắc nghiệm nghề** (`/student/career/quiz`):
  - 10 câu hỏi kiểu card swipe/click (Tôi thích... A/B/C/D)
  - Progress bar percent
  - Kết quả: card lớn animation reveal, tên nghề phù hợp nhất + top 3, mô tả, nút "Khám phá nghề này"

---

## 📄 TRANG 8: HỒ SƠ CÁ NHÂN

### `/student/profile`
**Layout:** 2 cột — Trái thông tin + Phải thống kê

**Trái (40%):**
- Avatar lớn 100px gradient (chữ cái đầu), có nút đổi màu
- Tên, lớp, email (editable form inline)
- Ngày tham gia
- Nút "Lưu thay đổi" + "Đổi mật khẩu"

**Phải (60%):**
- **Thẻ thành tích (Badges):** Grid badge icon (🥇 Bài học đầu tiên, 🎯 Quiz master, ⚡ Streak 7 ngày...) — màu vàng cho đạt được, xám cho chưa
- **Biểu đồ tiến độ:** Doughnut chart (Chart.js) % hoàn thành từng lớp
- **Timeline hoạt động gần đây** (7 ngày): list item mỗi hoạt động

---

## 📄 TRANG 9: QUẢN LÝ GIÁO VIÊN

### Quản lý bài học (`/teacher/lessons`)
- Bảng danh sách bài học: lọc theo lớp + chủ đề, có nút Thêm / Sửa / Xóa
- Form thêm/sửa: Modal với các field (lớp, chủ đề, tiêu đề, nội dung textarea, video URL, thứ tự)
- CRUD → đọc/ghi `lessons.json`

### Quản lý tài liệu (`/teacher/documents`)
- Tương tự trên, CRUD `documents.json`
- Có preview link tài liệu

### Theo dõi học sinh (`/teacher/students`)
- Bảng học sinh: tên, lớp, % hoàn thành, điểm TB trắc nghiệm, số Lab đã nộp
- Click vào học sinh: trang chi tiết với biểu đồ cá nhân (Chart.js) + danh sách bài đã làm

### Chấm bài Lab (`/teacher/grade_lab`)
- Danh sách bài Lab chờ chấm (filter theo loại Lab, lớp)
- Click vào bài: xem code/HTML/link, input điểm (0-10), nhập nhận xét, nút "Lưu đánh giá"
- Cập nhật `lab_submissions.json`

### Báo cáo (`/teacher/reports`)
- Chart.js: bar chart tiến độ theo lớp, line chart điểm trung bình theo tuần
- Bảng top 10 học sinh xuất sắc
- Export (tùy chọn, có thể bỏ qua)

---

## ⚙️ FLASK BACKEND — CẤU TRÚC CHI TIẾT

### `app.py`
```python
from flask import Flask
from auth import auth_bp
from student import student_bp
from teacher import teacher_bp

app = Flask(__name__)
app.secret_key = 'pixeledu_secret_2024'

app.register_blueprint(auth_bp, url_prefix='/auth')
app.register_blueprint(student_bp, url_prefix='/student')
app.register_blueprint(teacher_bp, url_prefix='/teacher')

@app.route('/')
def landing():
    return render_template('landing.html')

if __name__ == '__main__':
    app.run(debug=True)
```

### `utils.py` — Đọc/ghi JSON
```python
import json, os

DATA_DIR = 'data'

def read_json(filename):
    path = os.path.join(DATA_DIR, filename)
    if not os.path.exists(path):
        return {}
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

def write_json(filename, data):
    path = os.path.join(DATA_DIR, filename)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
```

### `auth.py` — Xác thực
```python
# Routes: GET/POST /auth/login, /auth/register, /auth/logout
# Session: session['user_id'], session['role'], session['name']
# Dùng werkzeug.security: generate_password_hash, check_password_hash
# Decorator login_required kiểm tra session
# Decorator role_required('teacher') cho trang giáo viên
```

### API endpoint chạy Python
```python
# POST /api/run_python
# Nhận: {"code": "..."}
# Chạy: subprocess với timeout 5s, capture stdout/stderr
# Trả về: {"output": "...", "error": "..."}
# Bảo mật: chặn import os, sys, subprocess trong code học sinh
```

---

## 🧩 DATA JSON MẪU — TẠO SẴN ĐỦ NỘI DUNG

### Tạo dữ liệu mẫu đầy đủ (seeder)
Tạo file `seed_data.py` để generate dữ liệu ban đầu:
- 2 tài khoản mẫu: 1 học sinh (lớp 6) + 1 giáo viên
- 20 bài học mẫu (5 bài mỗi lớp, có nội dung thật về Tin học THCS)
- 10 bộ câu hỏi trắc nghiệm (3-5 câu mỗi bài)
- 15 tài liệu mẫu (PDF links thật từ Bộ GD, YouTube links thật)
- 10 bài tập lập trình thi đấu (cả C++ và Python)
- 10 câu hỏi trắc nghiệm nghề nghiệp

---

## 🏃 HƯỚNG DẪN CHẠY DỰ ÁN

```bash
# 1. Cài dependencies
pip install flask werkzeug

# 2. Tạo dữ liệu mẫu
python seed_data.py

# 3. Chạy ứng dụng
python app.py

# 4. Truy cập
# Landing page: http://localhost:5000
# Login:        http://localhost:5000/auth/login
```

---

## ✅ CHECKLIST CUỐI CÙNG

Đảm bảo implement đầy đủ:
- [ ] Landing page đẹp với particle animation, 6 sections
- [ ] Đăng ký / Đăng nhập có validation, lưu JSON, session Flask
- [ ] Phân quyền: student chỉ xem, teacher có CRUD
- [ ] Dashboard 2 vai trò khác nhau hoàn toàn
- [ ] Module Bài học: danh sách + chi tiết + trắc nghiệm có tính giờ
- [ ] Module Tài liệu: lọc, tìm kiếm, giáo viên CRUD
- [ ] 5 Lab: Máy tính, Internet, Scratch (iframe), Python (run code), HTML (live preview)
- [ ] Thi đấu: danh sách, editor, nộp bài, leaderboard
- [ ] Hướng nghiệp: danh mục nghề, modal chi tiết, trắc nghiệm nghề
- [ ] Hồ sơ: chỉnh sửa thông tin, badges, biểu đồ
- [ ] Giáo viên: CRUD bài học, tài liệu, chấm Lab, xem báo cáo
- [ ] Responsive: hoạt động tốt trên mobile (sidebar collapse thành hamburger)
- [ ] Toàn bộ màu sắc theo bảng màu "Cyber Academy" đã định nghĩa
- [ ] Font Orbitron (heading) + Nunito (body) từ Google Fonts
- [ ] Animations: hover, transition, page load fade-in
- [ ] Không có trang nào để trống hoặc thiếu nội dung
```
