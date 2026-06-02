from werkzeug.security import generate_password_hash
from urllib.parse import quote_plus

from utils import now_iso, today_text, write_json


LESSON_TOPICS = {
    "6": [
        ("Thông tin và dữ liệu", "Thông tin trong máy tính"),
        ("Máy tính và cộng đồng", "Các bộ phận của máy tính"),
        ("Internet", "Tìm kiếm thông tin an toàn"),
        ("Thuật toán", "Mô tả thuật toán bằng lời"),
        ("Ứng dụng tin học", "Soạn thảo văn bản đầu tiên"),
    ],
    "7": [
        ("Mạng xã hội", "Văn hóa giao tiếp số"),
        ("Bảng tính", "Làm quen với ô tính và công thức"),
        ("Trình chiếu", "Thiết kế slide rõ ràng"),
        ("Thuật toán", "Rẽ nhánh trong thuật toán"),
        ("An toàn số", "Bảo vệ tài khoản cá nhân"),
    ],
    "8": [
        ("Dữ liệu", "Biểu diễn dữ liệu bằng bảng"),
        ("Lập trình", "Biến và kiểu dữ liệu trong Python"),
        ("Lập trình", "Vòng lặp for cơ bản"),
        ("Đồ họa", "Thiết kế poster số"),
        ("Đạo đức số", "Bản quyền nội dung số"),
    ],
    "9": [
        ("Web", "Cấu trúc trang HTML"),
        ("Web", "Trang trí bằng CSS"),
        ("Cơ sở dữ liệu", "Khái niệm bảng và bản ghi"),
        ("Lập trình", "Hàm trong Python"),
        ("Nghề nghiệp CNTT", "Bản đồ nghề công nghệ thông tin"),
    ],
}


def lesson_theory(grade, topic, title):
    return f"""
    <h2>Mục tiêu bài học</h2>
    <p>Trong bài <strong>{title}</strong>, học sinh lớp {grade} hiểu được kiến thức cốt lõi của chủ đề {topic.lower()} và biết áp dụng vào tình huống học tập hằng ngày.</p>
    <div class="note-box">Hãy đọc chậm, thử ví dụ nhỏ và ghi lại điều em thấy thú vị nhất.</div>
    <h2>Nội dung chính</h2>
    <p>Tin học không chỉ là sử dụng máy tính. Môn học giúp em tổ chức thông tin, giải quyết vấn đề, giao tiếp an toàn và sáng tạo sản phẩm số.</p>
    <ul>
      <li>Nhận biết khái niệm quan trọng trong bài.</li>
      <li>Thực hành bằng ví dụ gần gũi với lớp học.</li>
      <li>Tự đánh giá bằng câu hỏi trắc nghiệm cuối bài.</li>
    </ul>
    <h2>Ví dụ thực tế</h2>
    <p>Khi tìm tài liệu học tập, em cần chọn từ khóa chính xác, kiểm tra nguồn thông tin và lưu lại kết quả theo thư mục rõ ràng.</p>
    """


def lesson_video_url(grade, topic, title):
    query = quote_plus(f"Tin học lớp {grade} {title} {topic} bài giảng")
    return f"https://www.youtube.com/embed?listType=search&list={query}"


def build_lessons_and_quizzes():
    lessons = []
    quizzes = []
    order = 1
    for grade, items in LESSON_TOPICS.items():
        for index, (topic, title) in enumerate(items, start=1):
            lesson_id = f"l{grade}{index:02d}"
            quiz_id = f"q{grade}{index:02d}"
            lessons.append({
                "id": lesson_id,
                "grade": grade,
                "topic": topic,
                "title": title,
                "theory": lesson_theory(grade, topic, title),
                "images": ["https://images.unsplash.com/photo-1516321318423-f06f85e504b3"],
                "video_url": lesson_video_url(grade, topic, title),
                "order": order,
                "quiz_id": quiz_id,
                "created_by": "t001",
                "created_at": today_text(),
                "updated_at": today_text(),
            })
            quizzes.append({
                "id": quiz_id,
                "lesson_id": lesson_id,
                "questions": [
                    {
                        "id": f"{quiz_id}_1",
                        "question": f"Mục tiêu chính của bài '{title}' là gì?",
                        "options": ["A", "B", "C", "D"],
                        "answer": "B",
                        "explanation": "Bài học hướng tới hiểu khái niệm và biết áp dụng vào thực tế.",
                    },
                    {
                        "id": f"{quiz_id}_2",
                        "question": "Khi học Tin học, thói quen nào là tốt?",
                        "options": ["A. Chỉ ghi nhớ máy móc", "B. Thực hành và kiểm tra kết quả", "C. Bỏ qua lỗi", "D. Chia sẻ mật khẩu"],
                        "answer": "B",
                        "explanation": "Thực hành giúp biến kiến thức thành kỹ năng thật.",
                    },
                    {
                        "id": f"{quiz_id}_3",
                        "question": "Thông tin đáng tin cậy thường có đặc điểm nào?",
                        "options": ["A. Không rõ nguồn", "B. Có nguồn và ngày cập nhật", "C. Viết toàn chữ hoa", "D. Được gửi qua tin nhắn lạ"],
                        "answer": "B",
                        "explanation": "Nguồn và thời điểm cập nhật là dấu hiệu quan trọng để kiểm tra thông tin.",
                    },
                ],
            })
            order += 1
    return lessons, quizzes


def build_game_questions():
    grade_bank = {
        "6": [
            ("CPU là viết tắt của cụm từ nào?", ["Central Processing Unit", "Computer Power Unit", "Control Panel Unit", "Core Processor Unit"], 0, "Máy tính"),
            ("Đơn vị lưu trữ nhỏ nhất là gì?", ["Byte", "Kilobyte", "Bit", "Megabyte"], 2, "Dữ liệu"),
            ("Thiết bị nào dùng để nhập văn bản?", ["Màn hình", "Bàn phím", "Máy in", "Loa"], 1, "Phần cứng"),
            ("Phần mềm nào dùng để duyệt web?", ["Paint", "Chrome", "Calculator", "Notepad"], 1, "Internet"),
            ("Tệp thường được lưu trong đâu để dễ quản lý?", ["Thư mục", "RAM", "CPU", "Chuột"], 0, "Tệp và thư mục"),
            ("8 bit bằng bao nhiêu byte?", ["1 byte", "2 byte", "4 byte", "8 byte"], 0, "Dữ liệu"),
            ("Mật khẩu mạnh nên có đặc điểm nào?", ["Ngắn dễ nhớ", "Có chữ, số và ký tự đặc biệt", "Là ngày sinh", "Giống tên đăng nhập"], 1, "An toàn số"),
            ("Để sao chép tệp, phím tắt thường dùng là gì?", ["Ctrl + X", "Ctrl + C", "Ctrl + V", "Ctrl + Z"], 1, "Thư mục và tệp"),
            ("Thông tin trên Internet cần được làm gì trước khi tin?", ["Chia sẻ ngay", "Kiểm tra nguồn", "Bỏ qua tác giả", "Tin nếu có nhiều màu"], 1, "Internet"),
            ("Biểu tượng thùng rác trong hệ điều hành dùng để làm gì?", ["Lưu mật khẩu", "Chứa tệp đã xóa tạm", "Tăng tốc mạng", "In tài liệu"], 1, "Hệ điều hành"),
            ("Dữ liệu dạng nhị phân chỉ gồm các ký hiệu nào?", ["0 và 1", "A và B", "X và Y", "1 và 2"], 0, "Dữ liệu"),
            ("RAM có đặc điểm nào?", ["Lưu lâu dài khi tắt máy", "Bộ nhớ tạm khi máy hoạt động", "Thiết bị xuất hình ảnh", "Phần mềm diệt virus"], 1, "Máy tính"),
            ("Từ khóa tìm kiếm tốt thường như thế nào?", ["Rất dài và mơ hồ", "Ngắn, đúng trọng tâm", "Không dấu câu", "Toàn chữ in hoa"], 1, "Internet"),
            ("Thiết bị xuất dữ liệu hình ảnh là gì?", ["Bàn phím", "Màn hình", "Chuột", "Micro"], 1, "Phần cứng"),
            ("Khi gặp link lạ yêu cầu mật khẩu, em nên làm gì?", ["Nhập ngay", "Gửi cho bạn bè", "Kiểm tra và hỏi người lớn", "Tải file đính kèm"], 2, "An toàn số"),
        ],
        "7": [
            ("Công thức trong bảng tính thường bắt đầu bằng ký tự nào?", ["@", "=", "#", "&"], 1, "Bảng tính"),
            ("Ô tính là giao điểm của gì?", ["Hàng và cột", "Slide và ảnh", "Tệp và thư mục", "Chuột và bàn phím"], 0, "Bảng tính"),
            ("Hàm SUM trong bảng tính dùng để làm gì?", ["Tính tổng", "Tính trung bình", "Đếm chữ", "Sắp xếp"], 0, "Bảng tính"),
            ("Trang trình chiếu nên có văn bản như thế nào?", ["Rất nhiều chữ", "Ngắn gọn, rõ ý", "Chỉ dùng màu đỏ", "Không cần tiêu đề"], 1, "Trình chiếu"),
            ("Mạng xã hội an toàn cần tránh điều gì?", ["Tôn trọng người khác", "Chia sẻ mật khẩu", "Kiểm tra quyền riêng tư", "Báo cáo nội dung xấu"], 1, "Mạng xã hội"),
            ("Địa chỉ email hợp lệ thường chứa ký tự nào?", ["#", "@", "$", "%"], 1, "Internet"),
            ("Phishing là hình thức gì?", ["Lừa đảo lấy thông tin", "Tăng tốc máy", "Sao lưu dữ liệu", "Vẽ hình"], 0, "An toàn số"),
            ("Trong thuật toán, rẽ nhánh dùng khi nào?", ["Có điều kiện lựa chọn", "Không cần dữ liệu", "Chỉ để trang trí", "Luôn lặp mãi"], 0, "Thuật toán"),
            ("Hàm AVERAGE thường dùng để tính gì?", ["Tổng", "Trung bình", "Giá trị lớn nhất", "Số ký tự"], 1, "Bảng tính"),
            ("Khi thiết kế slide, màu chữ cần thế nào so với nền?", ["Tương phản rõ", "Giống nền", "Càng nhạt càng tốt", "Không quan trọng"], 0, "Trình chiếu"),
            ("Dữ liệu cá nhân nào không nên công khai?", ["Sở thích môn học", "Mật khẩu", "Tên môn học", "Tên trường trong bài tập"], 1, "An toàn số"),
            ("Lệnh IF trong bảng tính biểu diễn điều gì?", ["Điều kiện", "In ấn", "Vẽ hình", "Xóa tệp"], 0, "Bảng tính"),
            ("Bản quyền ảnh trên mạng có nghĩa là gì?", ["Ảnh nào cũng dùng được", "Cần tôn trọng quyền tác giả", "Chỉ ảnh màu mới có quyền", "Không liên quan học sinh"], 1, "Đạo đức số"),
            ("Khi bị bắt nạt trên mạng, em nên làm gì?", ["Im lặng chịu đựng", "Lưu bằng chứng và báo người lớn", "Đáp trả bằng lời xấu", "Chia sẻ rộng rãi"], 1, "Mạng xã hội"),
            ("Sắp xếp dữ liệu trong bảng tính giúp gì?", ["Dễ quan sát và phân tích", "Làm mất công thức", "Xóa toàn bộ bảng", "Tắt Internet"], 0, "Bảng tính"),
        ],
        "8": [
            ("Trong Python, biến dùng để làm gì?", ["Lưu giá trị", "Tắt máy", "Vẽ slide", "Xóa trình duyệt"], 0, "Python"),
            ("Kiểu dữ liệu số nguyên trong Python là gì?", ["str", "int", "bool", "list"], 1, "Python"),
            ("Câu lệnh nào dùng để in ra màn hình trong Python?", ["input()", "print()", "show()", "write()"], 1, "Python"),
            ("Vòng lặp for thường dùng khi nào?", ["Lặp qua dãy giá trị", "Chỉ chạy một lần", "Đổi mật khẩu", "Mở trình duyệt"], 0, "Python"),
            ("Dữ liệu dạng bảng gồm những thành phần nào?", ["Hàng và cột", "Ảnh và âm thanh", "CPU và RAM", "Chuột và loa"], 0, "Dữ liệu"),
            ("Trong Python, input() trả về kiểu dữ liệu gì?", ["int", "str", "bool", "float"], 1, "Python"),
            ("Biểu thức 5 % 2 cho kết quả gì?", ["1", "2", "2.5", "0"], 0, "Python"),
            ("Danh sách trong Python được viết bằng dấu nào?", ["{}", "[]", "()", "<>"], 1, "Python"),
            ("Bản quyền nội dung số yêu cầu điều gì?", ["Ghi nguồn khi sử dụng", "Luôn copy tự do", "Xóa tên tác giả", "Chỉ dùng cho game"], 0, "Đạo đức số"),
            ("Để chuyển chuỗi '8' thành số nguyên, dùng hàm nào?", ["str()", "int()", "list()", "bool()"], 1, "Python"),
            ("Câu lệnh if dùng để làm gì?", ["Kiểm tra điều kiện", "Lặp vô hạn", "In mọi tệp", "Tạo mật khẩu"], 0, "Python"),
            ("Thuật toán tốt nên có đặc điểm nào?", ["Rõ ràng và kết thúc được", "Càng mơ hồ càng hay", "Không cần đầu vào", "Chỉ viết bằng tiếng Anh"], 0, "Thuật toán"),
            ("Trong biểu đồ, trục thường giúp gì?", ["Đọc giá trị dữ liệu", "Tăng âm lượng", "Mã hóa mật khẩu", "Xóa bảng"], 0, "Dữ liệu"),
            ("Lệnh range(1, 5) tạo ra các số nào?", ["1,2,3,4", "1,2,3,4,5", "0,1,2,3,4", "5"], 0, "Python"),
            ("Lỗi cú pháp trong Python gọi là gì?", ["SyntaxError", "PasswordError", "SlideError", "MouseError"], 0, "Python"),
        ],
        "9": [
            ("Thẻ HTML nào dùng cho tiêu đề lớn nhất?", ["<p>", "<h1>", "<div>", "<img>"], 1, "HTML"),
            ("CSS dùng để làm gì?", ["Trang trí giao diện", "Lưu mật khẩu", "Chạy hệ điều hành", "Quét virus"], 0, "CSS"),
            ("Thuộc tính href thường dùng trong thẻ nào?", ["<a>", "<p>", "<h1>", "<body>"], 0, "HTML"),
            ("Trong CSS, color quy định điều gì?", ["Màu chữ", "Kích thước tệp", "Địa chỉ web", "Mật khẩu"], 0, "CSS"),
            ("Cơ sở dữ liệu giúp gì?", ["Lưu trữ và truy xuất dữ liệu có tổ chức", "Tăng độ sáng màn hình", "Tạo virus", "Tắt mạng"], 0, "Cơ sở dữ liệu"),
            ("Thẻ nào dùng để chèn ảnh trong HTML?", ["<img>", "<link>", "<table>", "<span>"], 0, "HTML"),
            ("Selector .box trong CSS chọn phần tử nào?", ["Có id box", "Có class box", "Thẻ box", "Tất cả phần tử"], 1, "CSS"),
            ("Hàm trong lập trình giúp gì?", ["Tái sử dụng đoạn lệnh", "Xóa dữ liệu", "Đổi màu màn hình", "Tắt bàn phím"], 0, "Python"),
            ("Bản ghi trong cơ sở dữ liệu tương ứng với gì?", ["Một hàng dữ liệu", "Một màu chữ", "Một mật khẩu", "Một trình duyệt"], 0, "Cơ sở dữ liệu"),
            ("HTTPS an toàn hơn HTTP vì điều gì?", ["Có mã hóa", "Luôn nhanh hơn", "Không cần mạng", "Không có địa chỉ"], 0, "An toàn mạng"),
            ("Nghề UI/UX liên quan nhiều đến việc gì?", ["Thiết kế trải nghiệm người dùng", "Sửa ổ cứng", "Lắp CPU", "Đào tiền ảo"], 0, "Nghề CNTT"),
            ("AI là viết tắt của cụm từ nào?", ["Artificial Intelligence", "Auto Internet", "Active Input", "Advanced Image"], 0, "Nghề CNTT"),
            ("Trong HTML, cấu trúc danh sách không thứ tự dùng thẻ nào?", ["<ul>", "<ol>", "<table>", "<form>"], 0, "HTML"),
            ("Trong CSS, margin là gì?", ["Khoảng cách bên ngoài phần tử", "Màu nền", "Kiểu chữ", "Đường dẫn ảnh"], 0, "CSS"),
            ("Chuyên viên an ninh mạng thường làm gì?", ["Bảo vệ hệ thống và dữ liệu", "Trang trí slide", "Soạn văn bản", "Vẽ poster"], 0, "Nghề CNTT"),
        ],
    }
    difficulties = ["easy"] * 5 + ["medium"] * 6 + ["hard"] * 4
    questions = []
    for grade, rows in grade_bank.items():
        for index, (question, options, correct_index, topic) in enumerate(rows):
            questions.append({
                "id": f"mq{grade}{index + 1:02d}",
                "grade": grade,
                "difficulty": difficulties[index],
                "question": question,
                "options": options,
                "correct_index": correct_index,
                "explanation": f"Đáp án đúng là {options[correct_index]}. Chủ đề liên quan: {topic}.",
                "topic": topic,
            })
    return questions


def build_virus_clues():
    return [
        {"id": "tc001", "trigger": "virus_found", "content": "Trojan ẩn mình trong file tưởng như hợp lệ. Luôn tải phần mềm từ nguồn chính thức.", "virus_type": "Trojan"},
        {"id": "tc002", "trigger": "virus_found", "content": "Worm tự lan truyền qua mạng. Cập nhật hệ điều hành giúp vá lỗ hổng.", "virus_type": "Worm"},
        {"id": "tc003", "trigger": "virus_found", "content": "Ransomware mã hóa dữ liệu và đòi tiền chuộc. Sao lưu định kỳ là tuyến phòng thủ quan trọng.", "virus_type": "Ransomware"},
        {"id": "tc004", "trigger": "virus_found", "content": "Spyware theo dõi hoạt động người dùng. Tránh cài ứng dụng không rõ nguồn.", "virus_type": "Spyware"},
        {"id": "tc005", "trigger": "virus_found", "content": "Adware hiển thị quảng cáo liên tục và có thể kéo theo mã độc khác.", "virus_type": "Adware"},
        {"id": "tc006", "trigger": "safe_area", "content": "Antivirus có thể nhận diện mã độc bằng chữ ký, hành vi và môi trường cách ly."},
        {"id": "tc007", "trigger": "safe_area", "content": "Firewall kiểm soát lưu lượng mạng vào ra theo quy tắc bảo mật."},
        {"id": "tc008", "trigger": "safe_area", "content": "HTTPS mã hóa dữ liệu. Kiểm tra ổ khóa trước khi nhập mật khẩu."},
        {"id": "tc009", "trigger": "number_hint", "content": "Con số trên ô cho biết số virus trong 8 ô xung quanh, giống Minesweeper."},
        {"id": "tc010", "trigger": "win", "content": "Kỹ năng suy luận giúp chuyên gia an ninh mạng phân tích dấu hiệu bất thường."},
    ]


def seed():
    lessons, quizzes = build_lessons_and_quizzes()
    users = [
        {
            "id": "u001",
            "name": "Nguyễn Văn An",
            "email": "an@example.com",
            "password_hash": generate_password_hash("123456"),
            "role": "student",
            "grade": "6",
            "class_name": "6A1",
            "avatar_color": "#00d4ff",
            "created_at": now_iso(),
            "points": 350,
            "badges": ["first_lesson", "quiz_master"],
        },
        {
            "id": "u002",
            "name": "Lê Minh Khôi",
            "email": "khoi@example.com",
            "password_hash": generate_password_hash("123456"),
            "role": "student",
            "grade": "7",
            "class_name": "7A2",
            "avatar_color": "#10b981",
            "created_at": now_iso(),
            "points": 420,
            "badges": ["first_lesson"],
        },
        {
            "id": "t001",
            "name": "Trần Thị Bình",
            "email": "binh@example.com",
            "password_hash": generate_password_hash("123456"),
            "role": "teacher",
            "subject": "Tin học",
            "school": "Trường THCS Pixel",
            "avatar_color": "#8b5cf6",
            "created_at": now_iso(),
        },
    ]

    documents = [
        {
            "id": f"d{index:03d}",
            "title": title,
            "type": doc_type,
            "url": url,
            "grades": grades,
            "description": description,
            "content": content,
            "uploaded_by": "t001",
            "created_at": today_text(),
        }
        for index, (title, doc_type, url, grades, description, content) in enumerate([
            ("Sách giáo khoa Tin học 6", "pdf", "", ["6"], "Tài liệu đọc thêm cho học sinh lớp 6.", "<h2>Thông tin và dữ liệu</h2><p>Tài liệu tóm tắt các khái niệm thông tin, dữ liệu, bit, byte và cách máy tính xử lý thông tin.</p><ul><li>Phân biệt thông tin và dữ liệu.</li><li>Nhận biết thiết bị vào, thiết bị ra.</li><li>Thực hành sắp xếp tệp trong thư mục.</li></ul>"),
            ("Video an toàn Internet", "video", "https://www.youtube.com/embed?listType=search&list=an+to%C3%A0n+internet+cho+h%E1%BB%8Dc+sinh+THCS", ["6", "7"], "Video gợi ý thảo luận về an toàn số.", "<p>Video được nhúng trong website để học sinh xem trực tiếp, không mở tab ngoài.</p>"),
            ("Bộ đề ôn tập Tin học 7", "exam", "", ["7"], "Câu hỏi ôn tập cuối học kỳ.", "<h2>Bộ đề ôn tập</h2><p>Gồm câu hỏi về bảng tính, trình chiếu, mạng xã hội và an toàn số.</p><ol><li>Nêu công dụng của hàm SUM.</li><li>Giải thích vì sao không nên chia sẻ mật khẩu.</li><li>Thiết kế bố cục slide cho bài thuyết trình 3 trang.</li></ol>"),
            ("Mẫu dự án HTML cá nhân", "drive", "", ["8", "9"], "Tệp mẫu để luyện thiết kế trang web.", "<h2>Dự án mẫu</h2><p>Tạo trang giới thiệu bản thân gồm tiêu đề, ảnh, đoạn văn, danh sách sở thích và liên kết nội bộ.</p><pre>&lt;h1&gt;Xin chào&lt;/h1&gt;\n&lt;p&gt;Đây là trang của em.&lt;/p&gt;</pre>"),
            ("Từ khóa tìm kiếm hiệu quả", "pdf", "", ["6", "7", "8", "9"], "Mẹo tìm kiếm thông tin học tập.", "<h2>Kỹ thuật tìm kiếm</h2><p>Dùng từ khóa ngắn, đúng trọng tâm; thêm dấu ngoặc kép khi cần tìm cụm chính xác; kiểm tra nguồn và ngày cập nhật.</p>"),
        ], start=1)
    ]

    lab_assignments = [
        {
            "id": "la001",
            "teacher_id": "t001",
            "lab_type": "python",
            "title": "In bảng cửu chương",
            "description": "Viết chương trình in bảng cửu chương từ 2 đến 9.",
            "deadline": "2026-12-31T23:59",
            "grades": ["8", "9"],
            "created_at": now_iso(),
        },
        {
            "id": "la002",
            "teacher_id": "t001",
            "lab_type": "html",
            "title": "Trang giới thiệu bản thân",
            "description": "Tạo trang HTML có tiêu đề, ảnh minh họa và ba đoạn văn.",
            "deadline": "2026-12-31T23:59",
            "grades": ["9"],
            "created_at": now_iso(),
        },
        {
            "id": "la003",
            "teacher_id": "t001",
            "lab_type": "scratch",
            "title": "Mèo kể chuyện",
            "description": "Tạo dự án Scratch có nhân vật, lời thoại và chuyển cảnh.",
            "deadline": "2026-12-31T23:59",
            "grades": ["6", "7"],
            "created_at": now_iso(),
        },
        {
            "id": "la004",
            "teacher_id": "t001",
            "lab_type": "basic",
            "title": "Sắp xếp thư mục học tập",
            "description": "Tạo cây thư mục gồm Tin hoc, Bai hoc, Hinh anh, Bai nop; mô tả cách đặt tên tệp rõ ràng.",
            "deadline": "2026-12-31T23:59",
            "grades": ["6", "7"],
            "created_at": now_iso(),
        },
        {
            "id": "la005",
            "teacher_id": "t001",
            "lab_type": "internet",
            "title": "Kiểm tra độ tin cậy của website",
            "description": "Tìm một website học tập, kiểm tra tác giả, ngày cập nhật, giao thức HTTPS và ghi nhận xét.",
            "deadline": "2026-12-31T23:59",
            "grades": ["6", "7", "8", "9"],
            "created_at": now_iso(),
        },
        {
            "id": "la006",
            "teacher_id": "t001",
            "lab_type": "python",
            "title": "Tính điểm trung bình môn",
            "description": "Nhập ba điểm kiểm tra, tính điểm trung bình và in ra xếp loại Đạt hoặc Cần cố gắng.",
            "deadline": "2026-12-31T23:59",
            "grades": ["8", "9"],
            "created_at": now_iso(),
        },
        {
            "id": "la007",
            "teacher_id": "t001",
            "lab_type": "html",
            "title": "Trang giới thiệu câu lạc bộ Tin học",
            "description": "Thiết kế trang HTML có tiêu đề, lịch sinh hoạt, danh sách thành viên và biểu mẫu đăng ký.",
            "deadline": "2026-12-31T23:59",
            "grades": ["8", "9"],
            "created_at": now_iso(),
        },
        {
            "id": "la008",
            "teacher_id": "t001",
            "lab_type": "scratch",
            "title": "Trò chơi né vật cản",
            "description": "Tạo trò chơi Scratch có nhân vật chính, vật cản rơi xuống, điểm số và màn hình kết thúc.",
            "deadline": "2026-12-31T23:59",
            "grades": ["6", "7"],
            "created_at": now_iso(),
        },
    ]

    contest_problems = [
        {
            "id": "p001",
            "title": "Tổng điểm hai bài kiểm tra",
            "difficulty": "easy",
            "description": "Trong lớp Tin học, mỗi học sinh có hai bài kiểm tra ngắn. Giáo viên muốn chương trình nhập điểm của hai bài và in ra tổng điểm để cập nhật nhanh vào bảng theo dõi. Hai điểm đều là số nguyên không âm. Nhiệm vụ của em là đọc hai số a và b, sau đó in ra a + b.",
            "input_format": "Một dòng chứa hai số nguyên a và b, cách nhau bởi một dấu cách. Điều kiện: 0 ≤ a, b ≤ 100.",
            "output_format": "In ra một số nguyên duy nhất là tổng điểm của hai bài kiểm tra.",
            "examples": [{"input": "7 8", "output": "15"}],
            "test_cases": [{"input": "7 8", "output": "15"}, {"input": "0 10", "output": "10"}],
            "tags": ["toán học", "nhập xuất", "cơ bản"],
            "points": 10,
        },
        {
            "id": "p002",
            "title": "Đếm số chẵn trong danh sách điểm",
            "difficulty": "medium",
            "description": "Một bảng điểm có n giá trị nguyên. Giáo viên muốn biết có bao nhiêu điểm là số chẵn để thống kê nhanh những điểm có thể chia đều thành các nhóm luyện tập. Em cần viết chương trình đọc n, sau đó đọc n số nguyên và đếm số lượng phần tử chia hết cho 2.",
            "input_format": "Dòng 1 chứa số nguyên n. Dòng 2 chứa n số nguyên, mỗi số cách nhau một dấu cách. Điều kiện: 1 ≤ n ≤ 1000, các số có giá trị từ -10^6 đến 10^6.",
            "output_format": "In ra số lượng số chẵn xuất hiện trong dãy.",
            "examples": [{"input": "5\n1 2 4 5 6", "output": "3"}],
            "test_cases": [{"input": "5\n1 2 4 5 6", "output": "3"}, {"input": "4\n-2 -1 0 3", "output": "2"}],
            "tags": ["vòng lặp", "mảng", "đếm"],
            "points": 20,
        },
        {
            "id": "p003",
            "title": "Mật khẩu đủ mạnh",
            "difficulty": "medium",
            "description": "Khi học an toàn số, học sinh được yêu cầu tự kiểm tra mật khẩu. Một mật khẩu được xem là đủ mạnh trong bài này nếu có ít nhất 8 ký tự, chứa ít nhất một chữ cái và ít nhất một chữ số. Hãy viết chương trình kiểm tra chuỗi nhập vào có đạt yêu cầu hay không.",
            "input_format": "Một dòng chứa chuỗi mật khẩu không có khoảng trắng. Độ dài chuỗi không vượt quá 100 ký tự.",
            "output_format": "In ra MANH nếu mật khẩu đạt yêu cầu, ngược lại in ra YEU.",
            "examples": [{"input": "TinHoc2026", "output": "MANH"}],
            "test_cases": [{"input": "TinHoc2026", "output": "MANH"}, {"input": "abcdefg", "output": "YEU"}],
            "tags": ["chuỗi", "an toàn số", "điều kiện"],
            "points": 25,
        },
        {
            "id": "p004",
            "title": "Tìm điểm cao nhất của lớp",
            "difficulty": "easy",
            "description": "Sau một bài trắc nghiệm Tin học, giáo viên có danh sách điểm của n học sinh. Em hãy giúp giáo viên tìm ra điểm cao nhất trong danh sách. Đây là bài luyện tập thao tác duyệt dãy và cập nhật giá trị lớn nhất.",
            "input_format": "Dòng 1 chứa n. Dòng 2 chứa n số nguyên là điểm của học sinh. Điều kiện: 1 ≤ n ≤ 1000, 0 ≤ điểm ≤ 10.",
            "output_format": "In ra điểm cao nhất.",
            "examples": [{"input": "6\n7 9 5 10 8 10", "output": "10"}],
            "test_cases": [{"input": "6\n7 9 5 10 8 10", "output": "10"}],
            "tags": ["mảng", "max", "duyệt dãy"],
            "points": 15,
        },
        {
            "id": "p005",
            "title": "Chuẩn hóa tên tệp bài nộp",
            "difficulty": "hard",
            "description": "Trong phòng Lab, học sinh thường đặt tên tệp lẫn chữ hoa và chữ thường. Để dễ quản lý, giáo viên muốn chuyển tên tệp về chữ thường và thay khoảng trắng bằng dấu gạch dưới. Em hãy viết chương trình nhận một dòng văn bản là tên tệp và in ra tên đã chuẩn hóa.",
            "input_format": "Một dòng chứa tên tệp, có thể có khoảng trắng. Độ dài không quá 200 ký tự.",
            "output_format": "In ra tên tệp sau khi chuyển toàn bộ về chữ thường và thay mỗi khoảng trắng bằng ký tự underscore _.",
            "examples": [{"input": "Bai Nop Python 01.py", "output": "bai_nop_python_01.py"}],
            "test_cases": [{"input": "Bai Nop Python 01.py", "output": "bai_nop_python_01.py"}],
            "tags": ["chuỗi", "xử lý văn bản", "lab"],
            "points": 35,
        },
    ]

    careers = [
        {
            "key": "software",
            "name": "Lập trình viên phần mềm",
            "group": "Lập trình phần mềm",
            "salary": "15-45 triệu/tháng",
            "description": "Xây dựng website, ứng dụng và công cụ số giải quyết nhu cầu thực tế.",
            "skills": ["Python", "HTML", "Tư duy thuật toán", "Làm việc nhóm"],
            "subjects": ["Thuật toán", "Python", "HTML/CSS", "Dự án nhóm"],
            "roadmap": ["Lớp 6-7: nắm chắc thuật toán, dữ liệu và thao tác máy tính.", "Lớp 8: luyện Python cơ bản, biến, điều kiện và vòng lặp.", "Lớp 9: học HTML/CSS, làm website cá nhân và dự án nhỏ.", "Sau THCS: học JavaScript, cơ sở dữ liệu và triển khai ứng dụng web."],
        },
        {
            "key": "ai",
            "name": "Kỹ sư trí tuệ nhân tạo",
            "group": "Trí tuệ nhân tạo",
            "salary": "25-70 triệu/tháng",
            "description": "Huấn luyện mô hình để máy tính nhận biết, dự đoán và hỗ trợ con người.",
            "skills": ["Toán", "Python", "Dữ liệu", "Kiên nhẫn thử nghiệm"],
            "subjects": ["Toán", "Python", "Dữ liệu", "Biểu đồ"],
            "roadmap": ["Lớp 6-7: rèn tư duy logic và đọc hiểu dữ liệu đơn giản.", "Lớp 8: học Python, danh sách và xử lý số liệu.", "Lớp 9: làm quen biểu đồ, dữ liệu bảng và bài toán dự đoán.", "Sau THCS: học machine learning cơ bản, xác suất và dự án AI nhỏ."],
        },
        {
            "key": "security",
            "name": "Chuyên viên an ninh mạng",
            "group": "An ninh mạng",
            "salary": "20-60 triệu/tháng",
            "description": "Bảo vệ hệ thống, phát hiện rủi ro và hướng dẫn người dùng an toàn.",
            "skills": ["Mạng máy tính", "Bảo mật", "Quan sát", "Đạo đức nghề nghiệp"],
            "subjects": ["An toàn số", "Internet", "Mạng máy tính", "Virus Hunter"],
            "roadmap": ["Lớp 6-7: học mật khẩu mạnh, phishing và văn hóa mạng.", "Lớp 8: hiểu mã độc, sao lưu và kiểm tra nguồn tải phần mềm.", "Lớp 9: học HTTPS, firewall, quyền riêng tư và phân tích rủi ro.", "Sau THCS: học mạng máy tính, Linux, bảo mật web và CTF cơ bản."],
        },
        {
            "key": "design",
            "name": "Nhà thiết kế UI/UX",
            "group": "Dữ liệu & Thiết kế",
            "salary": "15-50 triệu/tháng",
            "description": "Thiết kế trải nghiệm sản phẩm số dễ dùng, đẹp và phù hợp người học.",
            "skills": ["Thẩm mỹ", "Nghiên cứu người dùng", "Prototype", "Giao tiếp"],
            "subjects": ["Trình chiếu", "HTML/CSS", "Mỹ thuật số", "Thuyết trình"],
            "roadmap": ["Lớp 6-7: luyện bố cục, màu sắc và trình bày slide rõ ràng.", "Lớp 8: làm poster số, quan sát nhu cầu người dùng.", "Lớp 9: học HTML/CSS và dựng giao diện web đơn giản.", "Sau THCS: học Figma, wireframe, prototype và kiểm thử người dùng."],
        },
        {
            "key": "data",
            "name": "Chuyên viên phân tích dữ liệu",
            "group": "Dữ liệu & Thiết kế",
            "salary": "18-55 triệu/tháng",
            "description": "Thu thập, làm sạch và phân tích dữ liệu để tìm ra xu hướng hỗ trợ quyết định.",
            "skills": ["Bảng tính", "Python", "Biểu đồ", "Tư duy logic"],
            "subjects": ["Bảng tính", "Dữ liệu", "Biểu đồ", "Python"],
            "roadmap": ["Lớp 6-7: biết phân loại thông tin và đọc bảng dữ liệu.", "Lớp 8: luyện bảng tính, công thức và biểu đồ.", "Lớp 9: học Python xử lý danh sách và dữ liệu bảng.", "Sau THCS: học SQL, trực quan hóa dữ liệu và thống kê cơ bản."],
        },
        {
            "key": "network",
            "name": "Kỹ thuật viên mạng máy tính",
            "group": "Hạ tầng công nghệ",
            "salary": "14-40 triệu/tháng",
            "description": "Lắp đặt, vận hành và xử lý sự cố mạng trong trường học, doanh nghiệp hoặc trung tâm dữ liệu.",
            "skills": ["Mạng máy tính", "Thiết bị mạng", "Bảo trì", "Kiên nhẫn"],
            "subjects": ["Internet", "Mạng máy tính", "Phần cứng", "An toàn số"],
            "roadmap": ["Lớp 6-7: hiểu thiết bị máy tính, Internet và quy tắc dùng mạng.", "Lớp 8: học cách kiểm tra kết nối, trình duyệt và dịch vụ trực tuyến.", "Lớp 9: tìm hiểu địa chỉ IP, HTTPS, firewall và bảo trì cơ bản.", "Sau THCS: học cấu hình router, switch, Linux và chứng chỉ mạng nhập môn."],
        },
    ]

    career_questions = [
        {
            "id": f"cq{index}",
            "question": question,
            "options": [
                {"label": "Tạo ứng dụng", "career": "software"},
                {"label": "Khám phá dữ liệu thông minh", "career": "ai"},
                {"label": "Bảo vệ tài khoản", "career": "security"},
                {"label": "Thiết kế giao diện", "career": "design"},
                {"label": "Phân tích số liệu", "career": "data"},
                {"label": "Kết nối hệ thống mạng", "career": "network"},
            ],
        }
        for index, question in enumerate([
            "Em thích hoạt động nào nhất?",
            "Khi gặp lỗi, em thường muốn làm gì?",
            "Sản phẩm số nào làm em tò mò?",
            "Em muốn giúp người khác bằng cách nào?",
            "Môn học nào gần với sở thích của em?",
            "Em thích dự án nhóm kiểu nào?",
            "Khi học công nghệ, em chú ý điều gì?",
            "Em muốn thử vai trò nào trong câu lạc bộ Tin học?",
            "Điều gì khiến em thấy hào hứng?",
            "Em muốn sản phẩm của mình tạo ra tác động gì?",
        ], start=1)
    ]

    write_json("users.json", {"users": users})
    write_json("lessons.json", {"lessons": lessons})
    write_json("quizzes.json", {"quizzes": quizzes})
    write_json("documents.json", {"documents": documents})
    write_json("lab_assignments.json", {"assignments": lab_assignments})
    write_json("lab_submissions.json", {"submissions": []})
    write_json("contest_problems.json", {"problems": contest_problems})
    write_json("contest_submissions.json", {"submissions": []})
    write_json("career_quiz.json", {"questions": career_questions, "careers": careers})
    write_json("game_questions.json", {"millionaire": build_game_questions()})
    write_json("virus_maps.json", {"tech_clues": build_virus_clues()})
    write_json("game_scores.json", {"scores": []})
    write_json("game_leaderboard.json", {"millionaire": [], "virus": [], "overall": []})
    write_json("progress.json", {
        "lesson_progress": [
            {"student_id": "u001", "lesson_id": "l601", "completed_at": now_iso()},
            {"student_id": "u001", "lesson_id": "l602", "completed_at": now_iso()},
            {"student_id": "u002", "lesson_id": "l701", "completed_at": now_iso()},
        ],
        "quiz_results": [
            {"id": "qr001", "student_id": "u001", "lesson_id": "l601", "quiz_id": "q601", "score": 3, "total": 3, "answers": {}, "created_at": now_iso()},
            {"id": "qr002", "student_id": "u002", "lesson_id": "l701", "quiz_id": "q701", "score": 2, "total": 3, "answers": {}, "created_at": now_iso()},
        ],
        "activities": [
            {"id": "act001", "student_id": "u001", "text": "Hoàn thành bài Thông tin trong máy tính", "icon": "fa-book-open", "created_at": now_iso()},
            {"id": "act002", "student_id": "u001", "text": "Làm trắc nghiệm đạt 3/3", "icon": "fa-circle-check", "created_at": now_iso()},
        ],
    })


if __name__ == "__main__":
    seed()
    print("Đã tạo dữ liệu mẫu cho PIXEL EDU.")
