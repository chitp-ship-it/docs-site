# docs-site

Web tài liệu kiểu GitBook: thả file `.md` / `.docx` / `.html` vào `source/`, push lên GitHub là web tự cập nhật.

```powershell
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
.\.venv\Scripts\python scripts\build_docs.py serve   # xem thử ở http://127.0.0.1:8000
```

Hướng dẫn đầy đủ: `source/01-huong-dan/them-tai-lieu.md`.

- `source/` — nội dung (bạn sửa ở đây)
- `mkdocs.yml` — tên web, màu, tính năng
- `static/extra.css` — CSS thêm
- `docs/`, `site/`, `.mkdocs.gen.yml` — sinh tự động, không commit
