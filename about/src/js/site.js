/* Menu, collapsible sections, search, wikilink previews, project filters. */
(function () {
  "use strict";

  var dataEl = document.getElementById("site-data");
  var data = {};
  try { data = JSON.parse(dataEl ? dataEl.textContent : "{}"); } catch (e) { data = {}; }
  var root = document.body.getAttribute("data-root") || "";
  var phone = window.matchMedia("(max-width: 860px)");

  /* ---------- Phone menu ---------- */
  var menu = document.getElementById("site-menu");
  var openBtn = document.querySelector("[data-open-menu]");
  var searchBtn = document.querySelector("[data-open-search]");
  var closeBtn = menu && menu.querySelector("[data-close-menu]");

  function setMenu(open, focusSearch) {
    document.body.classList.toggle("menu-open", open);
    if (openBtn) openBtn.setAttribute("aria-expanded", String(open));
    if (open) {
      var target = focusSearch ? menu.querySelector(".menu-search input") : closeBtn;
      if (target) target.focus();
    } else if (openBtn) {
      openBtn.focus();
    }
  }
  if (openBtn) openBtn.addEventListener("click", function () { setMenu(true, false); });
  if (searchBtn) searchBtn.addEventListener("click", function () { setMenu(true, true); });
  if (closeBtn) closeBtn.addEventListener("click", function () { setMenu(false); });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && document.body.classList.contains("menu-open")) setMenu(false);
  });
  if (menu) {
    menu.addEventListener("click", function (e) {
      var a = e.target.closest("a");
      if (a && a.hash && document.body.classList.contains("menu-open")) setMenu(false);
    });
  }

  /* ---------- Sections that collapse on phones ---------- */
  var sections = Array.prototype.slice.call(document.querySelectorAll(".section"));

  function syncSections() {
    sections.forEach(function (s) {
      var btn = s.querySelector(".section-toggle");
      if (!btn) return;
      var open = true;
      if (phone.matches) {
        open = s.dataset.userOpen ? s.dataset.userOpen === "1" : s.dataset.mobile !== "closed";
      }
      s.classList.toggle("is-collapsed", !open);
      btn.setAttribute("aria-expanded", String(open));
    });
  }
  sections.forEach(function (s) {
    var btn = s.querySelector(".section-toggle");
    if (!btn) return;
    btn.addEventListener("click", function () {
      s.dataset.userOpen = s.classList.contains("is-collapsed") ? "1" : "0";
      syncSections();
    });
  });
  function openTarget() {
    if (!location.hash) return;
    var t = document.getElementById(decodeURIComponent(location.hash.slice(1)));
    var s = t && t.closest(".section");
    if (s) { s.dataset.userOpen = "1"; syncSections(); }
  }
  phone.addEventListener ? phone.addEventListener("change", function () {
    if (!phone.matches) document.body.classList.remove("menu-open");
    syncSections();
  }) : null;
  window.addEventListener("hashchange", openTarget);
  syncSections();
  openTarget();

  /* ---------- Search ---------- */
  var index = data.search || [];
  Array.prototype.forEach.call(document.querySelectorAll("[data-search]"), function (box) {
    var input = box.querySelector("input");
    var list = box.querySelector(".search-results");
    if (!input || !list) return;

    function render() {
      var q = input.value.trim().toLowerCase();
      list.innerHTML = "";
      if (!q) { list.hidden = true; return; }
      var words = q.split(/\s+/);
      var hits = index.filter(function (item) {
        var t = item.t.toLowerCase();
        return words.every(function (w) { return t.indexOf(w) !== -1; });
      }).slice(0, 8);
      if (!hits.length) {
        var empty = document.createElement("li");
        empty.className = "search-empty";
        empty.textContent = "No matches";
        list.appendChild(empty);
      }
      hits.forEach(function (h) {
        var li = document.createElement("li");
        var a = document.createElement("a");
        a.href = root + h.u;
        var t = document.createElement("span");
        t.textContent = h.t;
        var k = document.createElement("span");
        k.className = "search-kind";
        k.textContent = h.k;
        a.appendChild(t);
        a.appendChild(k);
        li.appendChild(a);
        list.appendChild(li);
      });
      list.hidden = false;
    }
    input.addEventListener("input", render);
    input.addEventListener("keydown", function (e) {
      if (e.key === "Enter") {
        var first = list.querySelector("a");
        if (first) { e.preventDefault(); location.href = first.href; }
      } else if (e.key === "Escape") {
        list.hidden = true;
      } else if (e.key === "ArrowDown") {
        var a = list.querySelector("a");
        if (a) { e.preventDefault(); a.focus(); }
      }
    });
    list.addEventListener("keydown", function (e) {
      var links = Array.prototype.slice.call(list.querySelectorAll("a"));
      var i = links.indexOf(document.activeElement);
      if (e.key === "ArrowDown" && i < links.length - 1) { e.preventDefault(); links[i + 1].focus(); }
      if (e.key === "ArrowUp") { e.preventDefault(); (i > 0 ? links[i - 1] : input).focus(); }
      if (e.key === "Escape") { list.hidden = true; input.focus(); }
    });
    document.addEventListener("click", function (e) {
      if (!box.contains(e.target)) list.hidden = true;
    });
  });

  /* ---------- Wikilink hover previews ---------- */
  var previews = data.previews || {};
  var card = null;
  var hideTimer = null;

  function hidePreview() {
    clearTimeout(hideTimer);
    hideTimer = setTimeout(function () { if (card) card.hidden = true; }, 150);
  }
  function showPreview(a) {
    var p = previews[a.getAttribute("data-slug")];
    if (!p || a.getAttribute("href").split("#")[0] === location.pathname.split("/").pop()) return;
    clearTimeout(hideTimer);
    if (!card) {
      card = document.createElement("div");
      card.className = "preview-card";
      card.setAttribute("role", "tooltip");
      card.addEventListener("mouseenter", function () { clearTimeout(hideTimer); });
      card.addEventListener("mouseleave", hidePreview);
      document.body.appendChild(card);
    }
    card.innerHTML = "";
    var kind = document.createElement("span");
    kind.className = "preview-kind" + (p.s ? " status-" + p.s : "");
    kind.textContent = p.k === "essay" ? "Essay" : "Note" + (p.s ? " · " + p.s : "");
    var title = document.createElement("span");
    title.className = "preview-title";
    title.textContent = p.t;
    var text = document.createElement("span");
    text.className = "preview-text";
    text.textContent = p.d || "";
    card.appendChild(kind);
    card.appendChild(title);
    card.appendChild(text);
    card.hidden = false;

    var r = a.getBoundingClientRect();
    var width = card.offsetWidth;
    var maxLeft = window.scrollX + document.documentElement.clientWidth - width - 12;
    card.style.left = Math.max(window.scrollX + 12, Math.min(r.left + window.scrollX, maxLeft)) + "px";
    card.style.top = r.bottom + window.scrollY + 8 + "px";
  }
  if (window.matchMedia("(hover: hover)").matches) {
    Array.prototype.forEach.call(document.querySelectorAll("a.wikilink[data-slug]"), function (a) {
      a.addEventListener("mouseenter", function () { showPreview(a); });
      a.addEventListener("mouseleave", hidePreview);
      a.addEventListener("focus", function () { showPreview(a); });
      a.addEventListener("blur", hidePreview);
    });
  }

  /* ---------- Project filters ---------- */
  var filterBtns = document.querySelectorAll("[data-filter]");
  Array.prototype.forEach.call(filterBtns, function (btn) {
    btn.addEventListener("click", function () {
      var f = btn.getAttribute("data-filter");
      Array.prototype.forEach.call(filterBtns, function (b) { b.setAttribute("aria-pressed", String(b === btn)); });
      Array.prototype.forEach.call(document.querySelectorAll("[data-category]"), function (c) {
        c.hidden = f !== "all" && c.getAttribute("data-category") !== f;
      });
    });
  });

  /* ---------- Random page ---------- */
  Array.prototype.forEach.call(document.querySelectorAll("[data-random]"), function (a) {
    a.addEventListener("click", function (e) {
      var pool = data.pages || [];
      if (!pool.length) return;
      e.preventDefault();
      location.href = root + pool[Math.floor(Math.random() * pool.length)];
    });
  });

  /* ---------- Highlight the current heading in "On this page" ---------- */
  var tocLinks = document.querySelectorAll(".rail-toc a");
  if (tocLinks.length && "IntersectionObserver" in window) {
    var byId = {};
    Array.prototype.forEach.call(tocLinks, function (l) { byId[l.getAttribute("href").slice(1)] = l; });
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        Array.prototype.forEach.call(tocLinks, function (l) { l.classList.remove("active"); });
        var link = byId[entry.target.id];
        if (link) link.classList.add("active");
      });
    }, { rootMargin: "0px 0px -70% 0px" });
    Object.keys(byId).forEach(function (id) {
      var h = document.getElementById(id);
      if (h) observer.observe(h);
    });
  }
})();
