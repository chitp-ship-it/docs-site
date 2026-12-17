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

/* Tô vàng theo ô tìm kiếm: ô còn chữ thì tô chữ đó trong bài, xoá hết chữ thì bỏ tô.
   Mở trang từ kết quả tìm kiếm (?h=...): điền sẵn từ khoá vào ô để người đọc thấy vì sao đang tô. */
(function () {
  var article = document.querySelector(".md-content__inner");
  var input = document.querySelector(".md-search__input");
  if (!article || !input) return;

  function clearMarks() {
    article.querySelectorAll("mark[data-md-highlight]").forEach(function (m) {
      var parent = m.parentNode;
      while (m.firstChild) parent.insertBefore(m.firstChild, m);
      parent.removeChild(m);
      parent.normalize();
    });
  }

  function escapeRe(s) { return s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"); }

  function highlight(query) {
    // tô nguyên cụm đã gõ ("tài khoản" không tô chữ "tài" trong "tài liệu")
    var words = query.trim().split(/\s+/).filter(Boolean).map(escapeRe);
    if (!words.length) return 0;
    var re = new RegExp(words.join("\\s+"), "gi");
    var walker = document.createTreeWalker(article, NodeFilter.SHOW_TEXT, {
      acceptNode: function (n) {
        if (!n.nodeValue.trim()) return NodeFilter.FILTER_REJECT;
        if (n.parentNode.closest("script, style, mark, .headerlink, .panel-hide")) return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      }
    });
    var nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    var count = 0;
    nodes.forEach(function (node) {
      var text = node.nodeValue;
      re.lastIndex = 0;
      if (!re.test(text)) return;
      re.lastIndex = 0;
      var frag = document.createDocumentFragment(), last = 0, m;
      while ((m = re.exec(text))) {
        if (m.index > last) frag.appendChild(document.createTextNode(text.slice(last, m.index)));
        var mark = document.createElement("mark");
        mark.setAttribute("data-md-highlight", "");
        mark.textContent = m[0];
        frag.appendChild(mark);
        last = m.index + m[0].length;
        count++;
      }
      if (last < text.length) frag.appendChild(document.createTextNode(text.slice(last)));
      node.parentNode.replaceChild(frag, node);
    });
    return count;
  }

  function setUrlTerm(q) {
    var url = new URL(location.href);
    if (q) url.searchParams.set("h", q); else url.searchParams.delete("h");
    history.replaceState(history.state, "", url.pathname + url.search + url.hash);
  }

  function sync() {
    var q = input.value.trim();
    clearMarks();
    if (q) highlight(q);
    setUrlTerm(q);
  }

  var timer;
  input.addEventListener("input", function () { clearTimeout(timer); timer = setTimeout(sync, 150); });
  var form = input.form;
  if (form) form.addEventListener("reset", function () { setTimeout(sync, 0); });

  // Mở từ kết quả tìm kiếm: điền từ khoá vào ô rồi tô lại theo cách trên (sau khi Material tô xong)
  function init() {
    var h = new URL(location.href).searchParams.get("h");
    if (h && !input.value) input.value = h;
    sync();
  }
  if (document.readyState === "complete") setTimeout(init, 300);
  else window.addEventListener("load", function () { setTimeout(init, 300); });
})();