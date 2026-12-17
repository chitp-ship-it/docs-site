/* Ẩn/hiện danh mục (trái) và mục lục (phải).
   - Nút "Ẩn" nằm ngay đầu mỗi cột.
   - Khi cột đang ẩn: một thẻ nhỏ dính ở mép màn hình để mở lại.
   Lựa chọn được nhớ giữa các lần mở (localStorage). */
(function () {
  var KEY = "docs-layout";
  var state = { nav: true, toc: true };
  try { Object.assign(state, JSON.parse(localStorage.getItem(KEY) || "{}")); } catch (e) {}

  var PANEL = {
    nav: { sidebar: ".md-sidebar--primary", hide: "« Ẩn danh mục", show: "Danh mục »" },
    toc: { sidebar: ".md-sidebar--secondary", hide: "Ẩn mục lục »", show: "« Mục lục" }
  };

  function save() { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {} }

  function apply() {
    document.body.classList.toggle("hide-nav", !state.nav);
    document.body.classList.toggle("hide-toc", !state.toc);
  }

  function toggle(k) { state[k] = !state[k]; save(); apply(); }

  function makeButton(cls, text, k, title) {
    var b = document.createElement("button");
    b.type = "button";
    b.className = cls;
    b.dataset.panel = k;
    b.textContent = text;
    b.title = title;
    b.addEventListener("click", function () { toggle(k); });
    return b;
  }

  Object.keys(PANEL).forEach(function (k) {
    var p = PANEL[k];
    var inner = document.querySelector(p.sidebar + " .md-sidebar__inner");
    if (!inner) return;  // trang không có cột này (vd. trang không có mục lục)
    inner.insertBefore(makeButton("panel-hide", p.hide, k, "Ẩn cột này để đọc rộng hơn"), inner.firstChild);
    document.body.appendChild(makeButton("panel-show panel-show--" + k, p.show, k, "Hiện lại cột này"));
  });

  apply();
})();

/* Tô vàng từ khoá: khi mở trang từ kết quả tìm kiếm (?h=...), Material tô mọi chỗ có từ khoá.
   Bỏ tô khi: bấm nút "✕ Bỏ tô", hoặc xoá trống ô tìm kiếm. */
(function () {
  function marks() { return document.querySelectorAll("mark[data-md-highlight]"); }

  function clearHighlight() {
    marks().forEach(function (m) {
      var parent = m.parentNode;
      while (m.firstChild) parent.insertBefore(m.firstChild, m);
      parent.removeChild(m);
      parent.normalize();
    });
    var url = new URL(location.href);
    if (url.searchParams.has("h")) {
      url.searchParams.delete("h");
      history.replaceState(history.state, "", url.pathname + url.search + url.hash);
    }
    var chip = document.querySelector(".highlight-clear");
    if (chip) chip.remove();
  }

  function addChip() {
    if (!marks().length || document.querySelector(".highlight-clear")) return;
    var term = new URL(location.href).searchParams.get("h") || "";
    var b = document.createElement("button");
    b.type = "button";
    b.className = "highlight-clear";
    b.title = "Bỏ tô vàng từ khoá tìm kiếm";
    b.innerHTML = 'Đang tô: <mark></mark> <span aria-hidden="true">✕</span> Bỏ tô';
    b.querySelector("mark").textContent = term;
    b.addEventListener("click", clearHighlight);
    document.body.appendChild(b);
  }

  var input = document.querySelector(".md-search__input");
  if (input) {
    input.addEventListener("input", function () { if (!input.value.trim()) clearHighlight(); });
  }
  var reset = document.querySelector('.md-search__form button[type="reset"]');
  if (reset) reset.addEventListener("click", clearHighlight);

  // Material tô sau khi trang tải xong: đợi một nhịp rồi mới thêm nút
  if (document.readyState === "complete") setTimeout(addChip, 300);
  else window.addEventListener("load", function () { setTimeout(addChip, 300); });
})();
