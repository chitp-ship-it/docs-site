# Cách thêm tài liệu

## 1. Thả file vào `source/`

| Loại file | Kết quả trên web |
|---|---|
| `.md` | Giữ nguyên |
| `.docx` | Tự đổi sang trang web, ảnh và bảng giữ lại |
| `.html` | Nhúng nguyên report vào trang, có nút mở toàn màn hình |
| ảnh, pdf... | Chép nguyên, link tới được |

Thư mục con = nhóm trên thanh bên trái. Đặt số ở đầu tên (`01-`, `02-`) để sắp thứ tự; số này không hiện trên web.
File `index.md` trong một thư mục là trang mở đầu của nhóm đó.

## 2. Xem thử trên máy

```powershell
.\.venv\Scripts\python scripts\build_docs.py serve
```

Mở <http://127.0.0.1:8000>. Sửa hoặc thêm file trong `source/`, trang tự tải lại.

## 3. Publish

```powershell
git add -A
git commit -m "Thêm tài liệu"
git push
```

GitHub Actions tự build và đưa lên GitHub Pages sau khoảng 1 phút.

!!! warning "Web public"
    Ai có link cũng xem được. Đừng đưa số liệu nội bộ, thông tin khách hàng hay khoá API vào `source/`.
