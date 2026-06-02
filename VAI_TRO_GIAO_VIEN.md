# 👩‍🏫 VAI TRÒ GIÁO VIÊN — WEBSITE HỌC TẬP TIN HỌC THCS

---

## 1. TỔNG QUAN

Giáo viên là người **vận hành nội dung** và **theo dõi chất lượng học tập** của học sinh. Không có quản trị viên nên giáo viên đảm nhận toàn bộ công việc quản lý nội dung trong hệ thống. Giáo viên **không thể học bài hay làm trắc nghiệm** như học sinh — giao diện dashboard hoàn toàn khác biệt, tập trung vào công cụ quản lý và phân tích.

---

## 2. ĐĂNG KÝ & ĐĂNG NHẬP

### Đăng ký tài khoản
- Điền: Họ tên, Email, Mật khẩu, chọn vai trò **"Giáo viên"**, Môn dạy (mặc định: Tin học), Trường công tác
- Tài khoản lưu vào `users.json` với `"role": "teacher"`
- Sau đăng ký → chuyển thẳng vào **Dashboard Giáo viên**

### Đăng nhập
- Nhập Email + Mật khẩu + chọn vai trò Giáo viên
- Flask session lưu: `session['user_id']`, `session['role'] = 'teacher'`, `session['name']`
- Tất cả route `/teacher/*` kiểm tra `session['role'] == 'teacher'`, nếu không → redirect login

---

## 3. DASHBOARD GIÁO VIÊN (`/teacher/dashboard`)

Màn hình tổng quan đầu tiên sau khi đăng nhập.

### 3.1 Thanh thống kê nhanh (4 card ngang)
| Card | Nội dung | Màu accent |
|------|----------|------------|
| 👨‍🎓 Tổng học sinh | Số tài khoản học sinh trong hệ thống | Cyan |
| 📝 Bài Lab chờ chấm | Số bài học sinh đã nộp chưa có điểm | Cam (cảnh báo) |
| 📚 Bài học đã tạo | Tổng bài học giáo viên đã đăng | Xanh lá |
| 📁 Tài liệu đã đăng | Tổng tài liệu trong kho | Tím |

### 3.2 Bảng học sinh gần đây
- Hiển thị 10 học sinh hoạt động gần nhất
- Cột: Tên | Lớp | % Hoàn thành | Điểm TB Trắc nghiệm | Bài Lab đã nộp | Nút "Xem chi tiết"
- Lọc nhanh theo lớp (6/7/8/9)

### 3.3 Biểu đồ tổng quan (Chart.js)
- **Bar chart:** So sánh tỷ lệ hoàn thành bài học theo từng lớp (6, 7, 8, 9)
- **Line chart:** Điểm trung bình trắc nghiệm theo tuần trong tháng hiện tại

### 3.4 Panel bài Lab chờ chấm
- List 5 bài Lab mới nhất chưa chấm: tên học sinh, loại Lab, thời gian nộp, nút "Chấm ngay →"

---

## 4. CHỨC NĂNG 1 — QUẢN LÝ BÀI HỌC (`/teacher/lessons`)

Giáo viên **toàn quyền thêm, sửa, xóa** nội dung bài học cho cả 4 lớp.

### 4.1 Xem danh sách bài học
- Bảng danh sách: lọc theo Lớp + Chủ đề
- Cột: STT | Lớp | Chủ đề | Tên bài | Video? | Có trắc nghiệm? | Thao tác
- Nút hành động mỗi hàng: ✏️ Sửa | 🗑️ Xóa | 👁️ Xem trước

### 4.2 Thêm bài học mới
Form modal hoặc trang riêng với các trường:
- **Lớp:** Dropdown (6 / 7 / 8 / 9)
- **Chủ đề:** Dropdown theo lớp (tự động load khi chọn lớp)
- **Tiêu đề bài học:** Text input
- **Nội dung lý thuyết:** Textarea HTML (có thể dùng SimpleMDE markdown editor CDN)
- **Link hình ảnh minh họa:** Text input URL
- **Link video YouTube:** Text input (lưu dạng embed URL)
- **Thứ tự hiển thị:** Number input
- Lưu → ghi vào `lessons.json`

### 4.3 Sửa bài học
- Load dữ liệu bài vào form, sửa và lưu lại → ghi đè `lessons.json`

### 4.4 Xóa bài học
- Xác nhận modal "Bạn có chắc muốn xóa bài này?" → xóa khỏi `lessons.json`
- Đồng thời xóa bộ trắc nghiệm tương ứng trong `quizzes.json`

### 4.5 Quản lý câu hỏi trắc nghiệm
- Mỗi bài học có nút "Quản lý trắc nghiệm →"
- Trang riêng: danh sách câu hỏi hiện tại của bài đó
- Thêm câu hỏi: điền câu hỏi + 4 đáp án A/B/C/D + chọn đáp án đúng + giải thích
- Sửa / Xóa từng câu hỏi
- Lưu vào `quizzes.json`

---

## 5. CHỨC NĂNG 2 — QUẢN LÝ KHO TÀI LIỆU (`/teacher/documents`)

### 5.1 Xem danh sách tài liệu
- Bảng lọc theo Lớp + Loại tài liệu (PDF / Video / Drive / Đề thi)
- Cột: Tên | Lớp | Loại | Ngày đăng | Link | Thao tác (Sửa / Xóa)

### 5.2 Thêm tài liệu mới
Form modal:
- **Tên tài liệu:** Text input
- **Loại:** Dropdown (PDF / Video YouTube / Google Drive / Bộ đề luyện tập / Tài liệu mở rộng / Dự án mẫu)
- **Link URL:** Text input (liên kết đến tài liệu ngoài)
- **Lớp áp dụng:** Checkbox chọn nhiều lớp (6 / 7 / 8 / 9)
- **Mô tả ngắn:** Textarea
- Lưu → ghi vào `documents.json` với `uploaded_by: teacher_id`

### 5.3 Sửa / Xóa tài liệu
- Giáo viên chỉ sửa/xóa được tài liệu **do mình đăng** (kiểm tra `uploaded_by`)
- Xác nhận trước khi xóa

---

## 6. CHỨC NĂNG 3 — QUẢN LÝ PHÒNG LAB (`/teacher/lab`)

### 6.1 Giao bài thực hành
- Trang "Giao bài Lab": chọn loại Lab (Python / HTML / Scratch / Máy tính / Internet)
- Điền: Tên bài tập, Mô tả yêu cầu, Deadline (ngày giờ), Lớp áp dụng
- Lưu vào `lab_assignments.json`
- Học sinh sẽ thấy bài tập này xuất hiện trong Lab tương ứng

### 6.2 Chấm bài Lab nộp (`/teacher/grade_lab`)
- **Danh sách bài chờ chấm:** lọc theo Loại Lab + Lớp + Trạng thái (Chờ chấm / Đã chấm)
- **Xem bài nộp:**
  - Lab Python / HTML: hiển thị code học sinh (syntax highlight, read-only)
  - Lab Scratch: hiển thị link + screenshot học sinh đã nộp
  - Lab Máy tính / Internet: hiển thị câu trả lời / checklist học sinh tự đánh dấu
- **Chấm điểm:**
  - Input điểm: 0 → 10 (number input)
  - Nhận xét: Textarea (giáo viên gõ feedback cụ thể)
  - Nút "💾 Lưu đánh giá" → cập nhật `lab_submissions.json` với `score`, `teacher_comment`, `status: "graded"`
- Học sinh sẽ thấy điểm và nhận xét trong trang Lab của mình

### 6.3 Thống kê Lab
- Số bài đã nộp / chưa nộp theo từng lớp
- Điểm trung bình Lab theo loại

---

## 7. CHỨC NĂNG 4 — QUẢN LÝ THI ĐẤU LẬP TRÌNH (`/teacher/contest`)

### 7.1 Thêm bài tập mới
Form:
- **Tên bài:** Text input
- **Độ khó:** Dropdown (Dễ / Trung bình / Khó)
- **Mô tả đề bài:** Textarea HTML
- **Định dạng Input:** Textarea
- **Định dạng Output:** Textarea
- **Test cases mẫu:** Thêm nhiều cặp Input / Expected Output (dynamic form, nút "+ Thêm test case")
- **Điểm:** Number input
- **Tag chủ đề:** Text input (vòng lặp, mảng, đệ quy...)
- Lưu → `contest_problems.json`

### 7.2 Xem bài nộp của học sinh
- Bảng: Học sinh | Bài tập | Ngôn ngữ | Kết quả (AC/WA/TLE) | Điểm | Thời gian nộp
- Lọc theo bài tập hoặc học sinh
- Click xem code đã nộp (read-only, syntax highlight)

### 7.3 Xem bảng xếp hạng
- Top học sinh theo tổng điểm thi đấu
- Lọc theo lớp

---

## 8. CHỨC NĂNG 5 — THEO DÕI HỌC SINH (`/teacher/students`)

### 8.1 Danh sách học sinh
- Bảng đầy đủ tất cả học sinh
- Cột: Tên | Lớp | Email | Ngày đăng ký | Điểm XP | % Hoàn thành | Trạng thái (Hoạt động / Không hoạt động)
- Tìm kiếm theo tên | Lọc theo lớp
- Sắp xếp theo: Tên / Điểm / % Hoàn thành

### 8.2 Trang chi tiết từng học sinh (`/teacher/students/<student_id>`)
- **Header:** Avatar + Tên + Lớp + Email + Ngày tham gia + Tổng điểm XP
- **Tiến độ bài học:** Progress bar từng chủ đề (bao nhiêu bài đã học / tổng bài)
- **Kết quả trắc nghiệm:** Bảng lịch sử làm trắc nghiệm (tên bài, điểm, ngày làm, số lần thử)
- **Bài Lab đã nộp:** Bảng (tên Lab, điểm, nhận xét giáo viên, ngày nộp)
- **Kết quả thi đấu:** Bảng (tên bài, kết quả, điểm, ngày nộp)
- **Biểu đồ cá nhân:** Line chart điểm theo tuần (Chart.js)

---

## 9. CHỨC NĂNG 6 — XEM BÁO CÁO TỔNG HỢP (`/teacher/reports`)

### 9.1 Báo cáo tiến độ lớp
- **Bộ lọc:** Chọn lớp (6/7/8/9) + Khoảng thời gian
- **Bar chart:** % hoàn thành bài học của từng học sinh trong lớp đó
- **Bảng xếp hạng:** Top học sinh theo điểm tổng trong lớp

### 9.2 Báo cáo trắc nghiệm
- **Bar chart:** Điểm trung bình trắc nghiệm theo từng chủ đề
- Xác định chủ đề học sinh làm kém nhất → giáo viên biết cần hỗ trợ thêm

### 9.3 Báo cáo Lab
- **Pie chart:** Tỷ lệ bài Lab đã nộp / chưa nộp / đã chấm
- Danh sách học sinh chưa nộp bài Lab (để nhắc nhở)

### 9.4 Báo cáo Thi đấu
- Tổng số bài AC toàn hệ thống
- Top 10 học sinh thi đấu xuất sắc nhất

---

## 10. HỒ SƠ GIÁO VIÊN (`/teacher/profile`)

- Xem và chỉnh sửa: Họ tên, Email, Trường, Môn dạy
- Đổi mật khẩu (nhập mật khẩu cũ → mật khẩu mới → xác nhận)
- Xem thống kê cá nhân: Số bài học đã tạo, Số tài liệu đã đăng, Số bài Lab đã chấm
- Lưu → cập nhật `users.json`

---

## 11. QUYỀN HẠN & GIỚI HẠN

| Hành động | Giáo viên | Học sinh |
|-----------|-----------|----------|
| Học bài / Xem nội dung | ❌ (không cần) | ✅ |
| Làm trắc nghiệm | ❌ | ✅ |
| Thêm / Sửa / Xóa bài học | ✅ | ❌ |
| Thêm / Sửa / Xóa tài liệu | ✅ (của mình) | ❌ |
| Giao bài Lab | ✅ | ❌ |
| Nộp bài Lab | ❌ | ✅ |
| Chấm bài Lab | ✅ | ❌ |
| Thêm bài thi đấu | ✅ | ❌ |
| Nộp bài thi đấu | ❌ | ✅ |
| Xem báo cáo toàn lớp | ✅ | ❌ |
| Xem tiến độ cá nhân | ❌ | ✅ (của mình) |
| Xem hồ sơ học sinh khác | ✅ | ❌ |

---

## 12. CẤU TRÚC DỮ LIỆU LIÊN QUAN GIÁO VIÊN

### `lab_assignments.json`
```json
{
  "assignments": [
    {
      "id": "la001",
      "teacher_id": "t001",
      "lab_type": "python",
      "title": "Bài tập vòng lặp for",
      "description": "Viết chương trình in bảng cửu chương từ 1 đến 9",
      "deadline": "2024-02-15T23:59:00",
      "grades": ["6", "7"],
      "created_at": "2024-02-01"
    }
  ]
}
```

### Trường bổ sung trong `lab_submissions.json`
```json
{
  "id": "ls001",
  "student_id": "u001",
  "lab_type": "python",
  "assignment_id": "la001",
  "code": "for i in range(1,10):\n    for j in range(1,10):\n        print(i*j)",
  "submitted_at": "2024-02-10T20:15:00",
  "status": "graded",
  "score": 9,
  "teacher_comment": "Bài làm tốt! Có thể thêm f-string để in đẹp hơn."
}
```

---

## 13. LUỒNG HOẠT ĐỘNG THỰC TẾ CỦA GIÁO VIÊN

```
Đăng nhập
    │
    ▼
Dashboard (xem tổng quan nhanh)
    │
    ├─► Vào buổi học mới:
    │       Thêm bài học → Thêm câu hỏi trắc nghiệm → Đăng tài liệu hỗ trợ
    │
    ├─► Giao bài thực hành:
    │       Vào Quản lý Lab → Tạo bài giao → Chọn lớp + deadline
    │
    ├─► Cuối tuần chấm bài:
    │       Vào Chấm Lab → Xem từng bài → Nhập điểm + nhận xét → Lưu
    │
    ├─► Theo dõi tiến độ:
    │       Vào Học sinh → Xem bảng tổng quan → Click vào học sinh yếu để xem chi tiết
    │
    └─► Báo cáo định kỳ:
            Vào Báo cáo → Xem biểu đồ → Xác định điểm yếu → Điều chỉnh nội dung
```
