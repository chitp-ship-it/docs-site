"""Sinh thư mục docs/ (MkDocs đọc) từ thư mục source/ (bạn thả file vào).

    source/  ->  docs/
      *.md     chép nguyên
      *.docx   đổi sang .md, ảnh tách ra thư mục <tên>_images/
      *.html   giữ file gốc + tạo trang .md nhúng nó (iframe tự co giãn chiều cao)
      khác     (ảnh, pdf, ...) chép nguyên

Cách dùng:
    python scripts/build_docs.py          # chỉ sinh docs/
    python scripts/build_docs.py serve    # sinh docs/, chạy web ở http://127.0.0.1:8000, tự cập nhật khi source/ đổi
    python scripts/build_docs.py build    # sinh docs/ rồi build web tĩnh ra site/
"""

from __future__ import annotations

import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "source"
DOCS = ROOT / "docs"
STATIC = ROOT / "static"  # css, logo... chép vào docs/assets/

# Word: map một số style tiếng Anh/tiếng Việt thường gặp sang heading
DOCX_STYLE_MAP = """
p[style-name='Title'] => h1:fresh
p[style-name='Subtitle'] => h2:fresh
p[style-name='Tiêu đề'] => h1:fresh
p[style-name='Heading 1'] => h1:fresh
p[style-name='Heading 2'] => h2:fresh
p[style-name='Heading 3'] => h3:fresh
p[style-name='Heading 4'] => h4:fresh
p[style-name='Quote'] => blockquote > p:fresh
"""

SKIP_NAMES = {".DS_Store", "Thumbs.db", "desktop.ini"}


def log(msg: str) -> None:
    print(f"[build_docs] {msg}", flush=True)


def has_h1(md: str) -> bool:
    return bool(re.search(r"^# \S", md, flags=re.M))


def fix_heading_levels(md: str) -> str:
    """Word hay dùng Heading 1 cho từng mục -> nhiều '# ' trong một trang, làm hỏng mục lục.
    Nếu có hơn một H1: giữ H1 ở dòng đầu (tiêu đề tài liệu), hạ mọi heading còn lại một bậc."""
    lines = md.split("\n")
    h1 = [i for i, l in enumerate(lines) if re.match(r"# \S", l)]
    if len(h1) <= 1:
        return md
    keep = 0 if h1[0] == 0 else None
    for i, l in enumerate(lines):
        if i != keep and re.match(r"#{1,5} \S", l):
            lines[i] = "#" + l
    return "\n".join(lines)


def nice_title(stem: str) -> str:
    """'01-huong-dan_su-dung' -> 'Huong dan su dung' (bỏ số thứ tự đầu tên file)."""
    s = re.sub(r"^\d+[\s._-]+", "", stem)
    s = re.sub(r"[_-]+", " ", s).strip()
    return s[:1].upper() + s[1:] if s else stem


# ---------- docx ----------

def convert_docx(src: Path, dst_md: Path) -> None:
    import mammoth
    from markdownify import markdownify

    img_dir_name = f"{src.stem}_images"
    img_dir = dst_md.parent / img_dir_name
    counter = {"n": 0}

    def save_image(image):
        counter["n"] += 1
        ext = (image.content_type or "image/png").split("/")[-1].replace("jpeg", "jpg").replace("x-emf", "emf")
        name = f"image{counter['n']}.{ext}"
        img_dir.mkdir(parents=True, exist_ok=True)
        with image.open() as fh:
            (img_dir / name).write_bytes(fh.read())
        return {"src": f"{img_dir_name}/{name}", "alt": image.alt_text or ""}

    with src.open("rb") as fh:
        result = mammoth.convert_to_html(
            fh,
            style_map=DOCX_STYLE_MAP,
            convert_image=mammoth.images.img_element(save_image),
        )

    md = markdownify(
        result.value,
        heading_style="ATX",
        bullets="-",
        table_infer_header=True,
        escape_underscores=False,
    )
    md = re.sub(r"\n{3,}", "\n\n", md).strip() + "\n"
    md = fix_heading_levels(md)
    if not has_h1(md):
        md = f"# {nice_title(src.stem)}\n\n{md}"
    dst_md.write_text(md, encoding="utf-8")

    warnings = [m.message for m in result.messages if m.type == "warning"]
    if warnings:
        log(f"  {src.name}: {len(warnings)} cảnh báo khi đổi Word (thường là style lạ, không ảnh hưởng nội dung)")


# ---------- html report ----------

IFRAME_PAGE = """# {title}

<div class="report-actions">
  <a class="md-button" href="{raw}" target="_blank" rel="noopener">Mở toàn màn hình ↗</a>
</div>

<iframe class="report-frame" src="{raw}" title="{title_attr}" loading="lazy"
        onload="try{{this.style.height=this.contentWindow.document.documentElement.scrollHeight+40+'px'}}catch(e){{}}"></iframe>
"""


def html_title(src: Path) -> str:
    text = src.read_text(encoding="utf-8", errors="ignore")[:20000]
    m = re.search(r"<title[^>]*>(.*?)</title>", text, flags=re.I | re.S)
    if m and m.group(1).strip():
        return html.unescape(re.sub(r"\s+", " ", m.group(1)).strip())
    return nice_title(src.stem)


def convert_html(src: Path, dst_md: Path) -> None:
    raw_name = f"{src.stem}.report.html"
    shutil.copy2(src, dst_md.parent / raw_name)
    title = html_title(src)
    # trang name.md được phục vụ tại name/  -> file gốc nằm ở ../name.report.html
    page = IFRAME_PAGE.format(
        title=title.replace("#", "\\#"),
        title_attr=html.escape(title, quote=True),
        raw=f"../{raw_name}",
    )
    dst_md.write_text(page, encoding="utf-8")


# ---------- dòng "cập nhật" kiểu báo dưới tiêu đề ----------

VN_TZ = timezone(timedelta(hours=7))
WEEKDAYS = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ nhật"]
AUTHOR = "SAFACO Logistics"  # tên hiện trước giờ cập nhật, kiểu tên tác giả trên báo
CLOCK_SVG = ('<svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" '
             'stroke="currentColor" stroke-width="2"/><path d="M12 7v5l3 2" fill="none" '
             'stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>')


def last_updated(src: Path) -> datetime:
    """Lần commit gần nhất chạm vào file; file chưa commit hoặc đang sửa thì lấy giờ sửa file."""
    ts = None
    try:
        dirty = subprocess.run(["git", "status", "--porcelain", "--", str(src)], cwd=ROOT,
                               capture_output=True, text=True, timeout=10).stdout.strip()
        if not dirty:
            out = subprocess.run(["git", "log", "-1", "--format=%ct", "--", str(src)], cwd=ROOT,
                                 capture_output=True, text=True, timeout=10).stdout.strip()
            ts = int(out) if out else None
    except (OSError, subprocess.SubprocessError, ValueError):
        pass
    if ts is None:
        ts = src.stat().st_mtime
    return datetime.fromtimestamp(ts, VN_TZ)


def add_updated_line(md_file: Path, src: Path) -> None:
    d = last_updated(src)
    line = (f'<p class="page-updated"><span class="page-updated__author">{AUTHOR},</span>'
            f'<time datetime="{d.isoformat()}" title="{WEEKDAYS[d.weekday()]}, {d:%d/%m/%Y}, {d:%H:%M} (GMT+7)">'
            f'{CLOCK_SVG}{d:%H:%M} {d:%d/%m/%Y}</time></p>')
    text = md_file.read_text(encoding="utf-8")
    m = re.search(r"^# .+$", text, flags=re.M)
    if m:
        text = text[:m.end()] + "\n\n" + line + "\n" + text[m.end():]
    else:
        text = line + "\n\n" + text
    md_file.write_text(text, encoding="utf-8")


# ---------- build ----------

def build() -> int:
    if not SOURCE.exists():
        SOURCE.mkdir()
    if DOCS.exists():
        shutil.rmtree(DOCS)
    DOCS.mkdir()

    count = 0
    for src in sorted(SOURCE.rglob("*")):
        if src.is_dir() or src.name in SKIP_NAMES or src.name.startswith("~$"):
            continue  # ~$xxx.docx là file khoá khi Word đang mở
        rel = src.relative_to(SOURCE)
        dst = DOCS / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        ext = src.suffix.lower()
        try:
            if ext == ".docx":
                convert_docx(src, dst.with_suffix(".md"))
            elif ext in (".html", ".htm"):
                convert_html(src, dst.with_suffix(".md"))
            else:
                shutil.copy2(src, dst)
            if ext in (".md", ".docx", ".html", ".htm"):
                count += 1
                if src.stem != "index":
                    add_updated_line(dst.with_suffix(".md"), src)
        except Exception as exc:  # một file lỗi không làm hỏng cả web
            log(f"  LỖI {rel}: {exc}")

    if STATIC.exists():
        shutil.copytree(STATIC, DOCS / "assets", dirs_exist_ok=True)

    if not (DOCS / "index.md").exists():
        (DOCS / "index.md").write_text("# Trang chủ\n\nChọn tài liệu ở thanh bên trái.\n", encoding="utf-8")

    write_nav_config()
    log(f"Đã sinh {count} trang từ source/ vào docs/")
    return count


# ---------- nav: tiêu đề lấy từ dòng '# ...' đầu trang, bỏ số thứ tự ở tên thư mục ----------

GEN_CONFIG = ROOT / ".mkdocs.gen.yml"


def page_title(md_file: Path) -> str:
    m = re.search(r"^# (.+)$", md_file.read_text(encoding="utf-8", errors="ignore"), flags=re.M)
    return m.group(1).strip().replace("\\#", "#") if m else nice_title(md_file.stem)


def nav_for(folder: Path) -> list:
    items = []
    index = folder / "index.md"
    if index.exists() and folder != DOCS:
        items.append(index.relative_to(DOCS).as_posix())
    for child in sorted(folder.iterdir(), key=lambda p: p.name.lower()):
        if child.is_dir():
            if child.name == "assets" and folder == DOCS:
                continue
            sub = nav_for(child)
            if sub:
                ci = child / "index.md"
                title = page_title(ci) if ci.exists() else nice_title(child.name)
                items.append({title: sub})
        elif child.suffix == ".md" and child.name != "index.md":
            items.append({page_title(child): child.relative_to(DOCS).as_posix()})
    return items


def to_yaml(items: list, indent: int = 2) -> str:
    pad = " " * indent
    out = []
    for it in items:
        if isinstance(it, str):
            out.append(f"{pad}- {json.dumps(it, ensure_ascii=False)}")
        else:
            (k, v), = it.items()
            if isinstance(v, list):
                out.append(f"{pad}- {json.dumps(k, ensure_ascii=False)}:")
                out.append(to_yaml(v, indent + 4))
            else:
                out.append(f"{pad}- {json.dumps(k, ensure_ascii=False)}: {json.dumps(v, ensure_ascii=False)}")
    return "\n".join(out)


def css_config() -> str:
    """Chép mỗi file .css/.js trong static/ thành tên có mã nội dung (extra.3f9a1c2b.css): file đổi thì
    tên đổi, trình duyệt và GitHub Pages không dùng lại bản cũ đã lưu."""
    out = ""
    for ext, key in ((".css", "extra_css"), (".js", "extra_javascript")):
        entries = []
        for f in sorted((DOCS / "assets").glob(f"*{ext}")):
            if re.search(rf"\.[0-9a-f]{{8}}\{ext}$", f.name):
                continue
            digest = hashlib.sha1(f.read_bytes()).hexdigest()[:8]
            hashed = f.with_name(f"{f.stem}.{digest}{ext}")
            shutil.copy2(f, hashed)
            entries.append(f"  - assets/{hashed.name}")
        if entries:
            out += f"{key}:\n" + "\n".join(entries) + "\n"
    return out


def write_nav_config() -> None:
    nav = []
    if (DOCS / "index.md").exists():
        nav.append({"Trang chủ": "index.md"})
    nav += nav_for(DOCS)
    GEN_CONFIG.write_text(
        "# Sinh tự động bởi scripts/build_docs.py — sửa mkdocs.yml, không sửa file này\n"
        "INHERIT: mkdocs.yml\n" + css_config() + "nav:\n" + to_yaml(nav) + "\n",
        encoding="utf-8",
    )


def snapshot() -> dict:
    return {
        str(p): p.stat().st_mtime
        for p in list(SOURCE.rglob("*")) + (list(STATIC.rglob("*")) if STATIC.exists() else [])
        if p.is_file()
    }


def watch_source() -> None:
    last = snapshot()
    while True:
        time.sleep(1.5)
        try:
            now = snapshot()
        except FileNotFoundError:
            continue
        if now != last:
            last = now
            log("source/ thay đổi, sinh lại docs/ ...")
            build()


def mkdocs(*args: str) -> int:
    env = {**os.environ, "NO_MKDOCS_2_WARNING": "1"}
    return subprocess.call([sys.executable, "-m", "mkdocs", *args, "-f", str(GEN_CONFIG)], cwd=ROOT, env=env)


def main() -> int:
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    build()
    if cmd == "serve":
        threading.Thread(target=watch_source, daemon=True).start()
        return mkdocs("serve", "--livereload", "-a", "127.0.0.1:8000")
    if cmd == "build":
        return mkdocs("build", "--clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())
