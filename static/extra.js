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
