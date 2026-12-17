/* Hai nút trên thanh trên cùng: ẩn/hiện danh mục (trái) và mục lục (phải). Lựa chọn được nhớ giữa các lần mở. */
(function () {
  var KEY = "docs-layout";
  var state = { nav: true, toc: true };
  try { Object.assign(state, JSON.parse(localStorage.getItem(KEY) || "{}")); } catch (e) {}

  var ICON = {
    nav: '<svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="2" fill="none" stroke="currentColor" stroke-width="2"/><rect x="3" y="4" width="7" height="16" rx="2" fill="currentColor"/></svg>',
    toc: '<svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="2" fill="none" stroke="currentColor" stroke-width="2"/><rect x="14" y="4" width="7" height="16" rx="2" fill="currentColor"/></svg>'
  };
  var LABEL = {
    nav: ["Ẩn danh mục bên trái", "Hiện danh mục bên trái"],
    toc: ["Ẩn mục lục bên phải", "Hiện mục lục bên phải"]
  };

  function apply() {
    document.body.classList.toggle("hide-nav", !state.nav);
    document.body.classList.toggle("hide-toc", !state.toc);
    ["nav", "toc"].forEach(function (k) {
      var b = document.querySelector('.layout-toggle[data-panel="' + k + '"]');
      if (!b) return;
      var label = LABEL[k][state[k] ? 0 : 1];
      b.title = label;
      b.setAttribute("aria-label", label);
      b.setAttribute("aria-pressed", String(!state[k]));
    });
  }

  function addButtons() {
    var anchor = document.querySelector(".md-header__inner .md-header__option") ||
                 document.querySelector(".md-header__inner .md-search");
    if (!anchor || document.querySelector(".layout-toggle")) return;
    ["nav", "toc"].forEach(function (k) {
      var b = document.createElement("button");
      b.type = "button";
      b.className = "md-header__button md-icon layout-toggle";
      b.dataset.panel = k;
      b.innerHTML = ICON[k];
      b.addEventListener("click", function () {
        state[k] = !state[k];
        try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {}
        apply();
      });
      anchor.parentNode.insertBefore(b, anchor);
    });
  }

  addButtons();
  apply();
})();
