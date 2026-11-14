# Kiểm thử giao diện trang giải toán (jsdom)

Công cụ tùy chọn (cần Node.js 18 trở lên), **chỉ dùng với CSDL phát triển**. Nó nạp trang `/` vào jsdom (mô phỏng trình duyệt, không phải trình duyệt thật), lần lượt chọn từng dạng bài, điền từng ví dụ có sẵn, bấm "Giải" qua máy chủ Django thật và kiểm tra kết quả hiển thị; sau đó đăng nhập, lưu bài và mở lại bài từ lịch sử.

```
cd tools/ui_test && npm install
# Terminal khác, tại thư mục gốc project (CSDL phát triển):
python manage.py migrate && python manage.py seed_course
python manage.py shell -c "from accounts.models import User; User.objects.create_user('ui_test', password='ui-test-pw-1', role='student')"
python manage.py runserver 8790
# Quay lại:
node ui_test.js http://127.0.0.1:8790
```
Kết quả mong đợi: `36/36` ví dụ đạt kiểm chứng (13 dạng bài), lỗi nhập hiển thị tiếng Việt, ô nhập đổi theo phép toán, lưu bài, mở lại từ lịch sử với cùng số bước, và có gợi ý minh họa.
Không dùng tài khoản `ui_test` ở môi trường thật.
