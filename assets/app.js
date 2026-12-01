/* 문제 채점과 풀이 기록, 화면 모드, 목차, 검색. 기록은 이 브라우저의 localStorage에만 남는다. */
(function () {
  "use strict";
  var PREFIX = "ml4aice:v1:";
  var page = document.body.getAttribute("data-page");

  function load(key) {
    try { return JSON.parse(localStorage.getItem(PREFIX + key) || "{}"); } catch (e) { return {}; }
  }
  function save(key, value) {
    try { localStorage.setItem(PREFIX + key, JSON.stringify(value)); } catch (e) { /* 저장 불가 환경에서는 기록 없이 동작 */ }
  }

  function parseNumber(text) {
    var t = String(text).trim().replace(/,/g, "").replace(/−/g, "-");
    var frac = t.match(/^(-?\d+(?:\.\d+)?)\s*\/\s*(\d+(?:\.\d+)?)$/);
    if (frac) return parseFloat(frac[1]) / parseFloat(frac[2]);
    if (/%$/.test(t)) return parseFloat(t) / 100;
    return /^-?(\d+\.?\d*|\.\d+)(e-?\d+)?$/i.test(t) ? parseFloat(t) : NaN;
  }

  function initQuiz(quiz) {
    var state = load(page);
    var items = Array.prototype.slice.call(quiz.querySelectorAll(".q"));
    var score = quiz.querySelector("[data-score]");

    function show(q, result) {
      q.classList.remove("is-ok", "is-ng");
      q.querySelector(".q__mark").textContent = "";
      if (!result) return;
      q.classList.add(result === "ok" ? "is-ok" : "is-ng");
      q.querySelector(".q__mark").textContent = result === "ok" ? "맞음" : "다시 볼 것";
      q.querySelector(".q__explain").hidden = false;
      if (q.dataset.type === "mc") {
        q.querySelectorAll(".opt").forEach(function (o) {
          o.classList.toggle("is-right", o.dataset.n === q.dataset.answer);
        });
      }
    }
    function summary() {
      var done = 0, ok = 0;
      items.forEach(function (q) {
        var r = state[q.dataset.qid];
        if (r) done += 1;
        if (r === "ok") ok += 1;
      });
      score.hidden = done === 0;
      score.textContent = "푼 문항 " + done + " / " + items.length + " · 맞은 문항 " + ok;
    }
    function record(q, result) {
      // 처음 낸 답의 결과만 기록한다. 다시 풀려면 기록을 지운다.
      if (!state[q.dataset.qid]) { state[q.dataset.qid] = result; save(page, state); }
      show(q, state[q.dataset.qid]);
      summary();
      initProgress();
    }

    items.forEach(function (q) { show(q, state[q.dataset.qid]); });
    summary();

    quiz.addEventListener("click", function (ev) {
      var opt = ev.target.closest(".opt");
      var btn = ev.target.closest("[data-act]");
      var q = ev.target.closest(".q");
      if (opt && q) {
        if (opt.dataset.n !== q.dataset.answer) opt.classList.add("is-picked");
        record(q, opt.dataset.n === q.dataset.answer ? "ok" : "ng");
        return;
      }
      if (!btn) return;
      var act = btn.dataset.act;
      if (act === "reset") {
        state = {}; save(page, state);
        items.forEach(function (it) {
          show(it, null);
          it.querySelector(".q__explain").hidden = true;
          it.querySelectorAll(".opt").forEach(function (o) { o.classList.remove("is-picked", "is-right"); });
          var input = it.querySelector("input"); if (input) input.value = "";
        });
        summary();
        return;
      }
      if (!q) return;
      if (act === "check") {
        var value = parseNumber(q.querySelector("input").value);
        if (isNaN(value)) { q.querySelector(".q__mark").textContent = "숫자로 입력해 주세요"; return; }
        var okNum = Math.abs(value - parseFloat(q.dataset.answer)) <= parseFloat(q.dataset.tol) + 1e-12;
        record(q, okNum ? "ok" : "ng");
      } else if (act === "reveal") {
        q.querySelector(".q__explain").hidden = false;
        if (q.dataset.type === "num") record(q, "ng");
      } else if (act === "self-ok" || act === "self-ng") {
        delete state[q.dataset.qid];
        record(q, act === "self-ok" ? "ok" : "ng");
      }
    });
    quiz.addEventListener("keydown", function (ev) {
      if (ev.key === "Enter" && ev.target.matches(".q__input input")) {
        ev.target.closest(".q").querySelector('[data-act="check"]').click();
      }
    });
  }

  function progressOf(key) {
    var state = load(key), done = 0, ok = 0;
    Object.keys(state).forEach(function (k) { done += 1; if (state[k] === "ok") ok += 1; });
    return { done: done, ok: ok };
  }

  // 표지 카드와 옆 목차에 문제 풀이 현황을 적는다
  function initProgress() {
    var solved = 0;
    document.querySelectorAll(".card[data-key]").forEach(function (li) {
      var total = parseInt(li.dataset.qcount, 10) || 0;
      var el = li.querySelector("[data-progress]");
      if (!total || !el) return;
      var p = progressOf(li.dataset.key);
      solved += p.done;
      el.textContent = p.done ? "문제 " + p.done + "/" + total + " · 맞음 " + p.ok : "문제 " + total + "문항";
      el.classList.toggle("is-done", p.done >= total);
    });
    var out = document.querySelector("[data-solved]");
    if (out) out.textContent = solved;
    document.querySelectorAll(".side__link[data-key]").forEach(function (a) {
      var total = parseInt(a.dataset.qcount, 10) || 0;
      var mark = a.querySelector("[data-mark]");
      if (!total || !mark) return;
      var p = progressOf(a.dataset.key);
      mark.textContent = p.done ? p.done + "/" + total : "";
      mark.classList.toggle("is-done", p.done >= total);
      if (p.done) mark.setAttribute("title", "푼 문항 " + p.done + " / " + total);
    });
  }

  function initTheme() {
    var btn = document.querySelector('[data-act="theme"]');
    if (!btn) return;
    btn.addEventListener("click", function () {
      var root = document.documentElement;
      var dark = root.getAttribute("data-theme")
        ? root.getAttribute("data-theme") === "dark"
        : window.matchMedia("(prefers-color-scheme: dark)").matches;
      var next = dark ? "light" : "dark";
      root.setAttribute("data-theme", next);
      try { localStorage.setItem("ml4aice:theme", next); } catch (e) { /* 저장 불가 환경 */ }
    });
  }

  function initMenu() {
    var btn = document.querySelector('[data-act="menu"]');
    var scrim = document.querySelector(".scrim");
    if (!btn) return;
    function set(open) {
      document.body.classList.toggle("menu-open", open);
      btn.setAttribute("aria-expanded", open ? "true" : "false");
      btn.setAttribute("aria-label", open ? "전체 목차 닫기" : "전체 목차 열기");
      if (scrim) scrim.hidden = !open;
    }
    btn.addEventListener("click", function () { set(!document.body.classList.contains("menu-open")); });
    if (scrim) scrim.addEventListener("click", function () { set(false); });
    document.addEventListener("keydown", function (ev) { if (ev.key === "Escape") set(false); });
    var cur = document.querySelector('.side__link[aria-current="page"]');
    var side = document.getElementById("sidebar");
    // 옆 목차 안에서만 스크롤한다(본문 스크롤 위치는 건드리지 않는다)
    if (cur && side) side.scrollTop = Math.max(0, cur.offsetTop - side.clientHeight / 2);
  }

  // 오른쪽 "이 페이지의 절"에서 지금 읽는 절을 표시한다
  function initScrollSpy() {
    var links = Array.prototype.slice.call(document.querySelectorAll(".secnav a"));
    if (!links.length || !("IntersectionObserver" in window)) return;
    var heads = links.map(function (a) { return document.getElementById(decodeURIComponent(a.getAttribute("href").slice(1))); });
    function update() {
      var line = window.innerHeight * 0.3, active = 0;
      heads.forEach(function (h, i) { if (h && h.getBoundingClientRect().top <= line) active = i; });
      links.forEach(function (a, i) { a.classList.toggle("is-active", i === active); });
    }
    var ticking = false;
    window.addEventListener("scroll", function () {
      if (ticking) return;
      ticking = true;
      requestAnimationFrame(function () { ticking = false; update(); });
    }, { passive: true });
    update();
  }

  function escapeHtml(t) {
    return t.replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; });
  }

  // 검색: 색인 파일은 처음 입력할 때 한 번만 읽는다
  function initSearch() {
    var input = document.querySelector(".search__input");
    var box = document.querySelector(".search__results");
    if (!input || !box) return;
    var loading = false, active = -1;

    function ensure(cb) {
      if (window.ML4AICE_SEARCH) return cb();
      if (loading) return;
      loading = true;
      var s = document.createElement("script");
      s.src = "assets/search-index.js";
      s.onload = cb;
      s.onerror = function () { box.hidden = false; box.innerHTML = '<p class="search__empty">검색 색인을 읽지 못했습니다.</p>'; };
      document.head.appendChild(s);
    }
    function run() {
      var q = input.value.trim().toLowerCase();
      active = -1;
      if (q.length < 2) { box.hidden = true; box.innerHTML = ""; return; }
      var words = q.split(/\s+/);
      var hits = [];
      window.ML4AICE_SEARCH.forEach(function (it) {
        var head = it.h.toLowerCase(), text = it.x.toLowerCase(), score = 0;
        for (var i = 0; i < words.length; i += 1) {
          var inHead = head.indexOf(words[i]) >= 0, at = text.indexOf(words[i]);
          if (!inHead && at < 0) return;
          score += inHead ? 10 : 1;
        }
        hits.push({ it: it, score: score, at: text.indexOf(words[0]) });
      });
      hits.sort(function (a, b) { return b.score - a.score; });
      if (!hits.length) { box.hidden = false; box.innerHTML = '<p class="search__empty">찾는 내용이 없습니다. 다른 낱말로 찾아보세요.</p>'; return; }
      box.innerHTML = hits.slice(0, 12).map(function (h) {
        var start = Math.max(0, h.at - 30);
        var snip = escapeHtml(h.it.x.slice(start, start + 110));
        var re = new RegExp("(" + words.map(function (w) { return escapeHtml(w).replace(/[.*+?^${}()|[\]\\]/g, "\\$&"); }).join("|") + ")", "gi");
        return '<a class="search__item" href="' + h.it.p + ".html#" + encodeURIComponent(h.it.id) + '">' +
          '<span class="search__where">' + escapeHtml(h.it.c) + "</span>" +
          '<span class="search__head">' + escapeHtml(h.it.h) + "</span>" +
          '<span class="search__snip">' + (start ? "… " : "") + snip.replace(re, "<mark>$1</mark>") + " …</span></a>";
      }).join("");
      box.hidden = false;
    }
    input.addEventListener("input", function () { ensure(run); });
    input.addEventListener("focus", function () { if (input.value.trim().length >= 2) ensure(run); });
    input.addEventListener("keydown", function (ev) {
      var items = box.querySelectorAll(".search__item");
      if (ev.key === "Escape") { box.hidden = true; input.blur(); return; }
      if (!items.length) return;
      if (ev.key === "ArrowDown" || ev.key === "ArrowUp") {
        ev.preventDefault();
        active = (active + (ev.key === "ArrowDown" ? 1 : -1) + items.length) % items.length;
        items.forEach(function (el, i) { el.classList.toggle("is-active", i === active); });
        items[active].scrollIntoView({ block: "nearest" });
      } else if (ev.key === "Enter") {
        ev.preventDefault();
        (items[active < 0 ? 0 : active]).click();
      }
    });
    document.addEventListener("click", function (ev) { if (!ev.target.closest(".search")) box.hidden = true; });
    document.addEventListener("keydown", function (ev) {
      if (ev.key === "/" && !/^(INPUT|TEXTAREA)$/.test(document.activeElement.tagName)) { ev.preventDefault(); input.focus(); }
    });
  }

  document.querySelectorAll(".quiz").forEach(initQuiz);
  initProgress();
  initTheme();
  initMenu();
  initScrollSpy();
  initSearch();
})();
