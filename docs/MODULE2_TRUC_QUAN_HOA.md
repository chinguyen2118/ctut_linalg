# Module 2 – Trực quan hóa (2D & 3D)

## Phạm vi kích thước
| Đối tượng | Kích thước hỗ trợ | Ghi chú |
|-----------|-------------------|---------|
| Vector | 2 hoặc 3 thành phần | ℝ² / ℝ³ |
| Ma trận vuông | **2×2 hoặc 3×3** | >3 không trực quan hình học |
| Hệ PT (mở rộng) | 2×3 hoặc 3×4 | đường thẳng / mặt phẳng |

Engine **tự nhận** số chiều từ dữ liệu nhập (không cần chọn tay).

## 6 mẫu
| Slug | Nội dung 2D | Nội dung 3D |
|------|-------------|-------------|
| vector-2d3d | tổ hợp, hình bình hành | + vector w, hình hộp, thể tích |
| span-independence | Span trong mặt phẳng | Span trong không gian, 3 vector |
| lines-planes | 2 đường thẳng | 3 mặt phẳng, giao điểm |
| linear-map-2d | ảnh hình vuông | ảnh khối lập phương (slug cũng nhận 3×3) |
| eigen-2d | phương riêng + đường tròn | phương riêng + mặt cầu |
| determinant-area | diện tích h.bình hành | thể tích hình hộp |

## API
`POST /truc-quan/api/render/` hoặc `/api/v1/viz/render/`

```json
{"slug": "determinant-area", "params": {"A": [[2,0,0],[0,3,0],[0,0,4]]}}
```

## Kiểm thử
```bash
PYTHONPATH=. python -m unittest visualization.tests.test_engine -v
```
