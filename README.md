# docs-site

Web tài liệu kiểu GitBook: thả file `.md` / `.docx` / `.html` vào `source/`, push lên GitHub là web tự cập nhật.

```powershell
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
.\.venv\Scripts\python scripts\build_docs.py serve   # xem thử ở http://127.0.0.1:8000
```

## Thêm tài liệu

| Loại file trong `source/` | Trên web |
|---|---|
| `.md` | Giữ nguyên |
| `.docx` | Tự đổi sang trang web, ảnh và bảng giữ lại |
| `.html` | Nhúng nguyên report vào trang, có nút mở toàn màn hình |
| ảnh, pdf... | Chép nguyên, link tới được |

- Thư mục con = nhóm trên thanh bên trái; `index.md` trong thư mục là trang mở đầu của nhóm.
- Đặt số đầu tên (`01-`, `02-`) để sắp thứ tự, số không hiện trên web. Tên trang lấy từ dòng `# ...` đầu file.
- Push lên `main` là GitHub Actions tự build và publish sau khoảng 1 phút.

**Web và repo đều công khai.** Trước khi thêm file Word có ảnh chụp màn hình, soát ảnh và che tên, email, username, ngày sinh của người thật. Không commit file `.docx` gốc chưa che (file `.docx` nằm trong repo ai cũng tải được).

- `source/` — nội dung (bạn sửa ở đây)
- `mkdocs.yml` — tên web, màu, tính năng
- `static/extra.css` — CSS thêm
- `docs/`, `site/`, `.mkdocs.gen.yml` — sinh tự động, không commit
