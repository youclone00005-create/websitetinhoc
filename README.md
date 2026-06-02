# PIXEL EDU - Website học Tin học THCS

Ứng dụng Flask dùng dữ liệu JSON, gồm hai vai trò học sinh và giáo viên theo đặc tả trong `MASTER_PROMPT_TinHoc_THCS.md`, `VAI_TRO_GIAO_VIEN.md` và module Game trong `GAME_MODULE_PROMPT.md`.

## Chạy dự án

```bash
pip install -r requirements.txt
python seed_data.py
python app.py
```

Truy cập `http://localhost:5000`.

## Deploy lên Render

Project đã có sẵn file deploy:

- `Procfile`: chạy `gunicorn app:app`.
- `render.yaml`: cấu hình Web Service Python cho Render.
- `.python-version`: chọn Python `3.12.7`.

### Đẩy code lên GitHub

```bash
git init
git add .
git commit -m "Initial PIXEL EDU Flask app"
git branch -M main
git remote add origin https://github.com/<username>/<repo>.git
git push -u origin main
```

### Tạo Web Service trên Render

1. Vào Render Dashboard → New → Web Service.
2. Connect repository GitHub vừa push.
3. Render có thể đọc `render.yaml`. Nếu nhập thủ công, dùng:
   - Language: `Python 3`
   - Build Command: `pip install -r requirements.txt && python seed_data.py`
   - Start Command: `gunicorn app:app`
4. Thêm env var nếu nhập thủ công:
   - `SECRET_KEY`: chuỗi bí mật bất kỳ
   - `FLASK_DEBUG`: `0`
   - `PYTHONUTF8`: `1`
   - `PYTHONIOENCODING`: `utf-8`
5. Deploy xong, Render sẽ cấp URL dạng `https://<ten-app>.onrender.com`.

Lưu ý: dự án đang dùng JSON file. File system mặc định của Render là tạm thời, nên dữ liệu phát sinh khi người dùng đăng ký/chơi/nộp bài có thể mất sau deploy/restart. Với bản demo thì ổn; nếu dùng thật nên gắn Persistent Disk hoặc chuyển sang database.

## Module Game

- Game Hub: `http://localhost:5000/games/`
- Ai là triệu phú Tin học: `http://localhost:5000/games/millionaire`
- Truy tìm Virus Máy tính: `http://localhost:5000/games/virus`
- Giáo viên quản lý câu hỏi game: `http://localhost:5000/teacher/game_questions`

## Tài khoản mẫu

- Học sinh: `an@example.com` / `123456`
- Giáo viên: `binh@example.com` / `123456`

## Dữ liệu

Toàn bộ dữ liệu nằm trong thư mục `data/` và được đọc ghi bằng UTF-8.
