# Cấu trúc source ctut_linalg (phiên bản 0.10 – Module 1 hoàn thiện, Module 2 giai đoạn 2D)

**Chú giải:** `★M1` = thuộc Module 1 (giải toán từng bước); `★M2` = thuộc Module 2 (trực quan hóa 2D, Plotly.js); `◇M2` = nền tảng dữ liệu của Module 2; `◇M3` = nền tảng dữ liệu cho Module 3 (AI, học liệu, đánh giá); không nhãn = hạ tầng dùng chung.
Tệp `__init__.py` rỗng (đánh dấu gói Python) không liệt kê. Thư mục rỗng chỉ còn tệp `__init__.py`, có thể xóa nếu muốn: accounts/management, analytics/tests, assessment/management, library/management, research/management, standardization/tests, tutor/management.
Thư mục `migrations/` mỗi ứng dụng chỉ có `0001_initial.py`.

## 1. Cây thư mục

```
ctut_linalg/
├── accounts/
│   ├── migrations/    ← 0001_initial.py
│   ├── templates/
│   │   └── accounts/
│   │       ├── admin_dashboard.html     Bảng điều khiển quản trị (trang web)
│   │       ├── lecturer_dashboard.html     Bảng điều khiển giảng viên
│   │       ├── research_dashboard.html     Bảng điều khiển nhóm nghiên cứu
│   │       └── student_dashboard.html     Góc học tập của sinh viên
│   ├── admin.py     Quản trị người dùng, hồ sơ; hành động cấp quyền giảng viên/nghiên cứu
│   ├── apps.py     Cấu hình ứng dụng; nạp signals
│   ├── forms.py     Biểu mẫu đăng nhập có chọn vai trò (sinh viên/giảng viên), kiểm tra đúng vai trò
│   ├── models.py     User (3 vai trò + is_researcher), StudentProfile, LecturerProfile, Department, Major, AdminClass
│   ├── permissions.py     role_required, researcher_required, managed_sections
│   ├── signals.py     Tự tạo hồ sơ sinh viên/giảng viên khi tạo tài khoản
│   ├── urls.py     Đăng nhập, đăng xuất, các bảng điều khiển
│   └── views.py     View bảng điều khiển theo vai trò; RoleLoginView (đăng nhập có chọn vai trò)
├── adminui/
│   ├── templates/
│   │   └── admin/
│   │       └── index.html     Giao diện bảng điều khiển /admin/ (thẻ số liệu, biểu đồ)
│   └── apps.py     Ứng dụng chứa mẫu bảng điều khiển Unfold
├── analytics/
│   ├── migrations/    ← 0001_initial.py
│   ├── admin.py     Quản trị nhật ký hoạt động, tiến độ (chỉ xem, có phạm vi theo giảng viên)
│   ├── apps.py
│   └── models.py     LearningActivity, TopicProgress, LearningProfile, Recommendation
├── api/
│   ├── urls.py    ★M1 /api/v1/: me, topics, solutions (lịch sử), viz (trực quan hóa)
│   ├── views.py    ★M1 DRF: SolutionList/Detail (xem, lưu, ghi chú), TopicList, MeView
│   └── viz_views.py    ★M2 API trực quan hóa: danh sách mẫu, dựng hình (JSON), cấu hình đã lưu, ghi hoạt động và phiên
├── assessment/
│   ├── migrations/    ← 0001_initial.py
│   ├── admin.py     Quản trị câu hỏi, bài kiểm tra (phạm vi theo giảng viên)
│   ├── apps.py
│   └── models.py     QuestionBank, Question (có solver_type/solver_input/answer_key), Assessment, Attempt, StudentAnswer
├── config/
│   ├── __init__.py     Nạp ứng dụng Celery khi Django khởi động
│   ├── admin_nav.py     Thanh điều hướng trang quản trị Unfold (12 nhóm, theo quyền)
│   ├── celery.py     Khai báo ứng dụng Celery
│   ├── settings.py     Cấu hình: CSDL (SQLite/MySQL/PostgreSQL), Redis/Celery, giao diện admin, WhiteNoise
│   ├── urls.py     Định tuyến gốc: /admin, /tai-khoan, /api/v1, /truc-quan, solver
│   └── wsgi.py     Điểm vào WSGI
├── core/
│   ├── management/
│   │   └── commands/
│   │       ├── ensure_superuser.py     Tạo superuser từ biến môi trường (Render)
│   │       ├── export_drawio.py     Xuất sơ đồ lớp CSDL ra draw.io
│   │       ├── export_excel.py     Xuất 65 bảng thành 65 sheet Excel
│   │       ├── export_schema.py     Xuất từ điển dữ liệu Markdown + ERD Mermaid
│   │       └── setup_admin_groups.py     Tạo nhóm quyền Giảng viên / Nhóm nghiên cứu
│   ├── migrations/    ← 0001_initial.py
│   ├── tests/
│   │   ├── test_admin.py     14 kiểm thử trang quản trị, phân quyền, an toàn múi giờ MySQL
│   │   ├── test_module1_infra.py    ★M1 21 kiểm thử: giải nền Celery, lịch sử lời giải, tiến trình con, Render, health
│   │   ├── test_netutil.py     8 kiểm thử xác định IP sau proxy và giới hạn tần suất theo tài khoản/IP
│   │   ├── test_p2_api.py    ★M1 9 kiểm thử API, lưu trữ, trang giải toán và gợi ý minh họa cho 13 dạng
│   │   ├── test_platform.py     29 kiểm thử: seed, ràng buộc CSDL, phân quyền, xuất schema/draw.io/Excel
│   │   ├── test_topbar_login.py     16 kiểm thử topbar và đăng nhập có chọn vai trò
│   │   └── test_viz_api.py    ★M2 18 kiểm thử API trực quan hóa: dựng hình, lưu, theo dõi, phiên, CSRF, trang
│   ├── admin.py     Quản trị AuditLog
│   ├── admin_base.py     Lớp ModelAdmin nền: tương thích theme, phạm vi dữ liệu giảng viên, người tạo tự gán
│   ├── admin_site.py     Callback Unfold: nhãn môi trường, dữ liệu bảng điều khiển
│   ├── admin_utils.py     Tương thích ngược (chuyển tiếp register_remaining)
│   ├── apps.py
│   ├── health.py    ★M1 /healthz/full: kiểm tra CSDL, cache, worker Celery; cho biết IP người gọi (client_ip_seen)
│   ├── models.py     AuditLog
│   ├── netutil.py     client_ip: lấy đúng IP người gọi sau reverse proxy tin cậy (TRUSTED_PROXY_COUNT)
│   └── tasks.py     Tác vụ Celery ping (kiểm tra worker)
├── courses/
│   ├── management/
│   │   └── commands/
│   │       └── seed_course.py    ★M2 Nạp CB003, 5 CLO, 4 chương, 21 chủ đề, 13 dạng bài (M1), 6 mẫu trực quan hóa lấy từ catalog (M2)
│   ├── migrations/    ← 0001_initial.py
│   ├── admin.py     Quản trị học phần, chương, lớp học phần, đăng ký
│   ├── apps.py
│   └── models.py     Course, CLO, Chapter, Topic, Lesson, Semester, ClassSection, Enrollment
├── deploy/
│   ├── ctut-celery.service     Mẫu systemd cho worker Celery (Linux)
│   └── ctut-gunicorn.service     Mẫu systemd cho Gunicorn (Linux)
├── docs/
│   ├── CAU_TRUC_SOURCE.md     Tài liệu cấu trúc source (cây thư mục có chú thích, hiện trạng Module 1, điểm xuất phát Module 2)
│   ├── CSDL_65_Bang.xlsx     65 bảng = 65 sheet Excel
│   ├── CSDL_SoDoLop.drawio     Sơ đồ lớp CSDL (mở bằng draw.io)
│   ├── DATA_DICTIONARY.md     Từ điển dữ liệu sinh tự động
│   ├── ERD.mmd     Sơ đồ quan hệ Mermaid
│   ├── MODULE1_CAC_DANG_BAI.md    ★M1 Các dạng bài, cách nhập, phạm vi, hợp đồng kết quả
│   ├── MODULE1_DO_TIN_CAY.md    ★M1 Ai tính gì (tự lập trình/thư viện), độ tin cậy, nguồn dữ liệu kiểm thử
│   ├── MODULE1_THIET_KE_CO_BAN_VA_TIEN_DE_MODULE2.md    ★M1 Thiết kế Module 1 và tiền đề Module 2
│   ├── MODULE2_THIET_KE.md    ★M2 Thiết kế Module 2: kiến trúc, mẫu 2D, API, bảo mật, kiểm chứng, lộ trình 3D
│   ├── PHIEN_BAN_VA_WINDOWS.md     Phiên bản phần mềm, chạy Windows/PyCharm, lỗi thường gặp
│   ├── QUAN_TRI_GIAO_DIEN.md     Giao diện quản trị Unfold, quyền theo vai trò
│   ├── THIET_KE_CSDL_VA_PHAN_QUYEN.md     Thiết kế CSDL, ma trận quyền, truy vết
│   └── TRIEN_KHAI_RENDER.md     Triển khai Render + PostgreSQL miễn phí
├── library/
│   ├── migrations/    ← 0001_initial.py
│   ├── admin.py     Quản trị học liệu (duyệt, phạm vi theo người tải lên)
│   ├── apps.py
│   └── models.py    ◇M3 Resource, ResourceTopic, LessonResource, KnowledgeDocument/Chunk/Embedding (RAG, chưa dùng)
├── research/
│   ├── migrations/    ← 0001_initial.py
│   ├── admin.py     Quản trị thực nghiệm, khảo sát, kết quả
│   ├── apps.py
│   └── models.py     Experiment, Group, ExperimentStudent, Test, TestResult, Survey*, Feedback, ResearchExport
├── scripts/
│   ├── 01_setup.bat     Windows: tạo venv, cài gói (MySQL), tạo .env
│   ├── 02_migrate_seed.bat     Windows: migrate + nạp dữ liệu nền + tài khoản mẫu
│   ├── run_production.bat     Windows: chạy thử chế độ sản xuất bằng Waitress
│   ├── run_tests.bat     Windows: chạy toàn bộ kiểm thử
│   ├── run_web.bat     Windows: chạy máy chủ phát triển
│   ├── run_worker.bat     Windows: chạy worker Celery (pool threads)
│   └── setup_mysql.sql     Tạo CSDL utf8mb4 và tài khoản MySQL
├── solver/
│   ├── engine/
│   │   ├── __init__.py    ★M1 solve(payload): điểm vào duy nhất của lõi; 13 dạng bài
│   │   ├── core.py    ★M1 Step, Check, Solution; tiện ích LaTeX (mat_tex, det_tex)
│   │   ├── determinant.py    ★M1 Định thức: cấp 2, Sarrus, Laplace, tam giác hóa; compute_det tự tính mọi định thức phụ (M_ij, Δ, p(λ))
│   │   ├── eigen.py    ★M1 Trị riêng: khai triển đa thức đặc trưng, vector riêng, chéo hóa (giải nghiệm dùng polyroots)
│   │   ├── exprparse.py    ★M1 Đọc biểu thức đa thức an toàn (không eval): hệ có tham số, ánh xạ tuyến tính, dạng toàn phương
│   │   ├── independence.py    ★M1 Độc lập tuyến tính, hạng hệ vector, cơ sở, số chiều
│   │   ├── linear_map.py    ★M1 Ánh xạ tuyến tính: ma trận từ công thức/ảnh cơ sở/đổi cơ sở, nhân, ảnh, hạng–số chiều
│   │   ├── matrix_calc.py    ★M1 Phép toán ma trận: cộng, trừ, nhân số, tổ hợp, nhân, chuyển vị, lũy thừa
│   │   ├── matrix_ops.py    ★M1 Ma trận nghịch đảo (điều kiện khả nghịch từng bước + Gauss–Jordan trên [A|I]) và hạng
│   │   ├── parametric.py    ★M1 Giải và biện luận hệ có tham số (khử Gauss với pivot chứa tham số, các trường hợp đặc biệt)
│   │   ├── parsing.py    ★M1 Đọc đầu vào an toàn (số, phân số, phương trình tuyến tính); giới hạn 8×8
│   │   ├── polyroots.py    ★M1 Giải phương trình đa thức bậc ≤ 4 từng bước (nghiệm hữu tỉ + Horner, bậc hai); dùng chung
│   │   ├── quadratic.py    ★M1 Dạng toàn phương: Lagrange (hàng + cột), chỉ số quán tính, Sylvester
│   │   ├── rowops.py    ★M1 Biến đổi sơ cấp theo hàng có ghi bước (Gauss/Gauss–Jordan), dùng chung
│   │   ├── systems.py    ★M1 Hệ phương trình: Gauss–Jordan (vô nghiệm/duy nhất/vô số), Cramer với Δ, Δⱼ tính từng bước
│   │   └── vector_space.py    ★M1 Tọa độ theo cơ sở, ma trận chuyển cơ sở, chứng minh không gian con
│   ├── management/
│   │   └── commands/
│   │       └── check_step_replay.py    ★M1 Lệnh áp dụng lại từng bước trên dữ liệu ngẫu nhiên (hạt giống)
│   ├── migrations/    ← 0001_initial.py
│   ├── templates/
│   │   └── solver/
│   │       └── index.html    ★M1 Trang giải toán: 13 dạng theo chương, lưu bài, lịch sử, nút xem minh họa (Module 2)
│   ├── tests/
│   │   ├── test_api.py    ★M1 8 kiểm thử API /api/solve/ (lỗi nhập, giới hạn tần suất, CORS)
│   │   ├── test_engine.py    ★M1 30 kiểm thử lõi: mẫu, biên, ngẫu nhiên, đối chiếu NumPy
│   │   ├── test_no_black_box.py    ★M1 5 kiểm thử chốt chặn P1: thư viện chỉ được gọi trong _verify*; định thức phụ hiển thị từng bước
│   │   ├── test_p2_types.py    ★M1 23 kiểm thử 7 dạng bài thêm ở P2 (so sánh trực tiếp NumPy/SymPy)
│   │   └── test_step_replay.py    ★M1 7 kiểm thử áp dụng lại từng bước
│   ├── admin.py    ★M1 Quản trị lời giải (chỉ xem, có bước và kiểm chứng), nhật ký, dạng bài
│   ├── apps.py    ★M1
│   ├── isolated_child.py    ★M1 Tiến trình con giải bài có giới hạn thời gian (Windows)
│   ├── middleware.py    ★M1 CSP frame-ancestors và CORS cho nhúng WordPress
│   ├── models.py    ★M1 ProblemType, Problem, Solution, SolutionStep, SolutionVerification, SolveLog
│   ├── persistence.py    ★M1 Lưu lời giải của người dùng đăng nhập + ghi hoạt động SOLVE
│   ├── runner.py    ★M1 Chạy solver trong tiến trình con có hạn thời gian
│   ├── step_replay.py    ★M1 Đọc LaTeX hiển thị, áp dụng lại phép biến đổi (kể cả hàng + cột), sinh bài ngẫu nhiên 12 dạng
│   ├── tasks.py    ★M1 Tác vụ Celery solve_task (giải nền, giới hạn thời gian)
│   ├── urls.py    ★M1 /, /api/solve/, /api/solve/async/, /api/solve/status/<id>/, /healthz
│   ├── views.py    ★M1 View trang chủ và API giải (đồng bộ, nền), giới hạn tần suất
│   └── viz_link.py    ★M1 Cầu nối Module 1 → 2: gợi ý mẫu trực quan hóa và tham số từ đề bài
├── standardization/
│   ├── migrations/    ← 0001_initial.py
│   ├── admin.py
│   ├── apps.py
│   └── models.py     StandardProcess, StandardDocument, TeachingScenario, ImplementationGuideline
├── templates/
│   ├── partials/
│   │   └── topbar.html     Thanh topbar dùng chung: điều hướng, nút Đăng nhập chọn vai trò, menu tài khoản
│   ├── registration/
│   │   └── login.html     Trang đăng nhập: chọn Sinh viên/Giảng viên rồi nhập tài khoản
│   └── base.html     Khung giao diện chung của các trang web (dùng topbar chung)
├── tools/
│   └── ui_test/
│       ├── README.md    ★M1 Hướng dẫn các công cụ kiểm thử giao diện (jsdom)
│       ├── package.json    ★M1 Phụ thuộc của công cụ kiểm thử giao diện (jsdom)
│       ├── ui_test.js    ★M1 Kiểm thử giao diện trang giải toán: mọi dạng bài, lưu bài, lịch sử, liên kết minh họa
│       ├── validate_figures.js    ★M2 Kiểm tra dữ liệu hình bằng Plotly.validate và dựng thật newPlot/animate
│       └── viz_ui_test.js    ★M2 Kiểm thử giao diện trang trực quan hóa (jsdom + Plotly thật + máy chủ thật)
├── tutor/
│   ├── migrations/    ← 0001_initial.py
│   ├── admin.py    ◇M3 Quản trị hội thoại, lượt gọi AI (chỉ xem)
│   ├── apps.py    ◇M3
│   └── models.py    ◇M3 Conversation, Message (origin, verified), MessageSource, AIRequest, MessageFeedback
├── visualization/
│   ├── engine/
│   │   ├── __init__.py    ★M2 render(slug, params) → JSON cho Plotly; validate; describe (danh sách mẫu, 3D 'sắp có')
│   │   ├── catalog.py    ★M2 Danh mục mẫu: hợp đồng tham số, mặc định, mô tả, câu hỏi gợi ý (nguồn duy nhất, seed đọc từ đây)
│   │   ├── params.py    ★M2 Kiểm tra tham số theo schema → VizError (thông báo tiếng Việt)
│   │   ├── plot2d.py    ★M2 Dựng dữ liệu Plotly 2D: đường, đa giác, mũi tên, khung nhìn, thanh trượt hoạt hình
│   │   └── templates2d.py    ★M2 6 bộ dựng hình 2D (định thức, biến đổi, trị riêng, hệ pt, không gian sinh, vector)
│   ├── management/
│   │   └── commands/
│   │       └── export_viz_figures.py    ★M2 Xuất dữ liệu hình của mọi mẫu ra JSON để kiểm tra bằng Plotly.js
│   ├── migrations/    ← 0001_initial.py
│   ├── static/
│   │   └── visualization/
│   │       ├── PLOTLY_LICENSE.txt    ★M2 Giấy phép MIT của Plotly.js
│   │       ├── README.md    ★M2 Nguồn gốc, cách nâng cấp Plotly.js và kế hoạch gói 3D
│   │       └── plotly-cartesian.min.js    ★M2 Plotly.js 4.1.2 bản chỉ có đồ thị 2D (MIT), đặt cục bộ
│   ├── templates/
│   │   └── visualization/
│   │       └── index.html    ★M2 Trang trực quan hóa: menu mẫu 2D/3D, ô điều khiển từ schema, Plotly, lưu cấu hình
│   ├── tests/
│   │   └── test_engine.py    ★M2 28 kiểm thử hình học và kiểm tra tham số của engine
│   ├── admin.py    ◇M2 Quản trị mẫu trực quan hóa, phiên tương tác
│   ├── apps.py    ◇M2
│   ├── models.py    ◇M2 VizTemplate (param_schema), Visualization (tham số + thư viện + kết quả), VizSession
│   ├── urls.py    ★M2 Định tuyến trang /truc-quan/
│   └── views.py    ★M2 View trang trực quan hóa
├── wordpress-plugin/
│   └── ctut-linalg/
│       └── ctut-linalg.php    ★M1 Plugin WordPress: shortcode [ctut_linalg] nhúng trang giải toán
├── .env.example     Mẫu biến môi trường; sao chép thành .env
├── .gitattributes     Ép dấu xuống dòng LF cho *.sh, CRLF cho *.bat
├── .gitignore     Không đưa .env, venv, dữ liệu lên Git
├── Dockerfile     Đóng gói Docker (Gunicorn); chưa dùng trong triển khai hiện tại
├── README.md     Tổng quan, cách chạy, danh mục tài liệu
├── build.sh     Lệnh build cho Render: cài gói, collectstatic, migrate, nạp dữ liệu nền
├── manage.py     Điểm vào lệnh quản lý Django
├── render.yaml     Blueprint Render: web Free + PostgreSQL Free
├── requirements-mysql.txt     Thêm mysqlclient cho máy dùng MySQL
└── requirements.txt     Gói cài đặt cơ bản (PostgreSQL/Render)
```

## 2. Quy mô
158 tệp (không tính tệp `__init__.py` rỗng, các bản migration và `package-lock.json`). Số dòng Python (không tính migration): solver 4.363, core 2.176, visualization 1.272, config 392, accounts 390, courses 352, api 276, research 270, assessment 237, library 156, tutor 116, analytics 108, standardization 66, adminui 6.
Kiểm thử: 216 (Module 1: 30 lõi, 23 cho 7 dạng bài thêm ở P2, 7 áp dụng lại từng bước, 5 chốt chặn, 8 API, 9 API/lưu trữ/trang giải toán; Module 2: 28 engine, 18 API/trang; 16 topbar và đăng nhập, 8 xác định IP và giới hạn tần suất; 14 trang quản trị, 21 hạ tầng, 29 nền tảng). Đạt trên SQLite, PostgreSQL 16 và MySQL 8.0.

## 3. Module 1 – tóm tắt (hoàn thiện P1 và P2)
13 dạng bài, mọi giá trị hiển thị do mã dự án tự tính từng bước, thư viện chỉ đối chiếu (có kiểm thử chốt chặn); 18.073 bước áp dụng lại khớp. Chi tiết: `docs/MODULE1_CAC_DANG_BAI.md`, `docs/MODULE1_DO_TIN_CAY.md`.
Còn lại: mục "hệ phương trình tuyến tính chuẩn" (2.6) chờ định nghĩa; nhập ma trận dạng lưới; ghi `VIEW_STEP` và cập nhật `TopicProgress`; chấm đáp án bằng solver (thuộc Module 3); bộ 20–30 bài mẫu do giảng viên duyệt; dùng thử trên trình duyệt thật.

## 4. Module 2 – hiện trạng (giai đoạn 2D)
Thiết kế chi tiết, số liệu kiểm chứng và giới hạn: `docs/MODULE2_THIET_KE.md`.
- **Kiến trúc:** engine Python/NumPy (`visualization/engine/`, không phụ thuộc Django) trả **dữ liệu JSON** cho Plotly.js vẽ ở trình duyệt; hoạt hình (thanh t, góc θ) chạy hoàn toàn ở trình duyệt từ dữ liệu `frames`.
- **6 mẫu 2D:** định thức và diện tích, phép biến đổi tuyến tính, trị riêng, đường thẳng và hệ phương trình, không gian sinh, vector và tổ hợp tuyến tính. Mẫu 3D hiện "sắp có".
- **API:** `/api/v1/viz/` (danh sách mẫu, dựng hình, cấu hình đã lưu, ghi hoạt động, ghi phiên).
- **Giao diện:** `/truc-quan/`, ô điều khiển dựng từ schema; nút xem minh họa từ trang giải toán; thanh topbar chung có nút đăng nhập chọn vai trò sinh viên/giảng viên.
- **Chưa làm:** 3D; xem thử trên trình duyệt thật; đo độ trễ trên Render; đánh giá hiệu quả học tập (cần thực nghiệm).

## 5. Lệnh thường dùng
`python manage.py test` · `python manage.py seed_course [--demo]` · `python manage.py setup_admin_groups` · `python manage.py check_step_replay --seed 777 --n 300` · `python manage.py export_viz_figures --out figs.json` · `python manage.py export_schema | export_drawio | export_excel` · `celery -A config worker -l info` · kiểm thử giao diện: `tools/ui_test/README.md`
