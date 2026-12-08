/* 문제 채점과 풀이 기록, 화면 모드, 목차, 검색. 기록은 이 브라우저의 localStorage에만 남는다. */
(function () {
  "use strict";
  var PREFIX = "ml4aice:v1:";
  var page = document.body.getAttribute("data-page");
  var REDUCED = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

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
      // 방금 채점한 문항에만 반응 효과를 준다
      var cls = state[q.dataset.qid] === "ok" ? "just-ok" : "just-ng";
      q.classList.remove("just-ok", "just-ng");
      void q.offsetWidth;
      q.classList.add(cls);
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
      function apply() { root.setAttribute("data-theme", next); }
      // 전환 효과가 건너뛰어지거나 실패해도 화면 모드는 반드시 바뀌게 한다(apply 는 여러 번 불러도 결과가 같다)
      if (document.startViewTransition && !REDUCED) {
        try {
          var t = document.startViewTransition(apply);
          if (t && t.ready && t.ready.catch) t.ready.catch(apply);
        } catch (e) { apply(); }
        setTimeout(apply, 400);
      } else {
        apply();
      }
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


  // ---------- 시각 효과 (움직임 줄이기 설정이면 건너뛴다) ----------

  // 스크롤하면 나타나기: 화면 아래에 있는 그림·상자·문항·카드에만 붙인다
  function initReveal() {
    if (REDUCED || !("IntersectionObserver" in window)) return;
    var els = document.querySelectorAll(".diagram, .callout, .q, .card, .stats li, .prose > .code, .prose > table");
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        en.target.classList.add("is-in");
        io.unobserve(en.target);
      });
    }, { rootMargin: "0px 0px -6% 0px" });
    var row = 0, lastTop = null;
    els.forEach(function (el) {
      var r = el.getBoundingClientRect();
      if (r.top < window.innerHeight * 0.92) return;       // 처음부터 보이는 것은 그대로 둔다
      if (el.matches(".card, .stats li")) {                  // 같은 줄의 카드는 차례로 나타난다
        row = lastTop !== null && Math.abs(r.top - lastTop) < 4 ? row + 1 : 0;
        lastTop = r.top;
        el.style.setProperty("--delay", row * 70 + "ms");
      }
      el.classList.add("reveal");
      io.observe(el);
    });
    // 주소의 #위치로 바로 들어온 경우 등, 혹시 남은 요소는 잠시 뒤 모두 보이게 한다
    window.addEventListener("load", function () {
      setTimeout(function () {
        document.querySelectorAll(".reveal:not(.is-in)").forEach(function (el) {
          if (el.getBoundingClientRect().top < window.innerHeight) el.classList.add("is-in");
        });
      }, 300);
    });
  }

  // 표지의 숫자를 0에서부터 올린다
  function initCountUp() {
    if (REDUCED) return;
    document.querySelectorAll(".stats strong").forEach(function (el) {
      var target = parseInt(el.textContent, 10);
      if (!target) return;
      var start = null;
      function tick(t) {
        if (start === null) start = t;
        var k = Math.min(1, (t - start) / 700);
        el.textContent = Math.round(target * (1 - Math.pow(1 - k, 3)));
        if (k < 1) requestAnimationFrame(tick);
      }
      el.textContent = "0";
      requestAnimationFrame(tick);
    });
  }

  // 읽은 정도를 고리로 보여 주는 "맨 위로" 단추와 위쪽 막대 그림자
  function initScrollChrome() {
    var C = 2 * Math.PI * 20;
    var btn = document.createElement("button");
    btn.type = "button";
    btn.className = "totop";
    btn.setAttribute("aria-label", "맨 위로");
    btn.innerHTML = '<svg class="totop__ring" viewBox="0 0 48 48" width="48" height="48" aria-hidden="true">' +
      '<defs><linearGradient id="totop-grad" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="var(--brand)"/><stop offset="1" stop-color="var(--accent)"/></linearGradient></defs>' +
      '<circle class="totop__track" cx="24" cy="24" r="20"/><circle class="totop__bar" cx="24" cy="24" r="20" stroke-dasharray="' + C + '" stroke-dashoffset="' + C + '"/></svg>' +
      '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M12 19V6M6 11l6-6 6 6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
    document.body.appendChild(btn);
    var bar = btn.querySelector(".totop__bar");
    btn.addEventListener("click", function () { window.scrollTo({ top: 0, behavior: REDUCED ? "auto" : "smooth" }); });
    var ticking = false;
    function update() {
      ticking = false;
      var max = document.documentElement.scrollHeight - window.innerHeight;
      var k = max > 0 ? Math.min(1, window.scrollY / max) : 0;
      bar.setAttribute("stroke-dashoffset", C * (1 - k));
      btn.classList.toggle("is-on", window.scrollY > 500);
      document.body.classList.toggle("is-scrolled", window.scrollY > 8);
    }
    window.addEventListener("scroll", function () { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
    update();
  }

  // 도해를 누르면 크게 본다
  function initLightbox() {
    var box = null, last = null;
    function close() {
      if (!box) return;
      box.remove(); box = null;
      if (last) last.focus();
    }
    function open(img) {
      last = img;
      box = document.createElement("div");
      box.className = "lightbox";
      box.setAttribute("role", "dialog");
      box.setAttribute("aria-modal", "true");
      box.setAttribute("aria-label", "그림 크게 보기. 누르거나 Esc 키로 닫습니다.");
      box.tabIndex = -1;
      var big = document.createElement("img");
      big.src = img.currentSrc || img.src;
      big.alt = img.alt;
      box.appendChild(big);
      var x = document.createElement("button");
      x.type = "button";
      x.className = "lightbox__close";
      x.setAttribute("aria-label", "닫기");
      x.innerHTML = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>';
      box.appendChild(x);
      box.addEventListener("click", close);
      document.body.appendChild(box);
      box.focus();
    }
    document.querySelectorAll(".diagram img").forEach(function (img) {
      img.tabIndex = 0;
      img.setAttribute("role", "button");
      img.setAttribute("aria-label", (img.alt || "그림") + " (크게 보기)");
      img.addEventListener("click", function () { open(img); });
      img.addEventListener("keydown", function (ev) { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); open(img); } });
    });
    document.addEventListener("keydown", function (ev) { if (ev.key === "Escape") close(); });
  }

  // 부록 C: Keras 코드와 PyTorch 코드를 나란히 보거나 한쪽만 본다
  function initPairs() {
    var first = document.querySelector(".pair");
    if (!first) return;
    document.body.classList.add("has-pairs");
    var views = [["both", "나란히 보기"], ["keras", "Keras만"], ["pytorch", "PyTorch만"]];
    var bar = document.createElement("div");
    bar.className = "pairbar";
    bar.setAttribute("role", "group");
    bar.setAttribute("aria-label", "코드 보기 방식");
    bar.innerHTML = '<span class="pairbar__label">코드 보기</span>' + views.map(function (v) {
      return '<button type="button" data-view="' + v[0] + '">' + v[1] + "</button>";
    }).join("");
    var prose = first.closest(".prose");
    prose.insertBefore(bar, prose.firstChild);
    function set(view) {
      document.body.setAttribute("data-fwview", view);
      bar.querySelectorAll("button").forEach(function (b) { b.setAttribute("aria-pressed", b.dataset.view === view ? "true" : "false"); });
      try { localStorage.setItem("ml4aice:fwview", view); } catch (e) { /* 저장 불가 환경 */ }
    }
    bar.addEventListener("click", function (ev) {
      var b = ev.target.closest("button[data-view]");
      if (b) set(b.dataset.view);
    });
    var saved = "both";
    try { saved = localStorage.getItem("ml4aice:fwview") || "both"; } catch (e) { /* 기본값 사용 */ }
    set(saved);
  }

  // 코드 블록: 종류 꼬리표(코드, 출력)와 복사 단추
  function copyText(text) {
    function legacy() {      // clipboard API가 없거나 거부된 경우(file:// 로 연 경우, 권한이 없는 경우)
      return new Promise(function (resolve, reject) {
        var ta = document.createElement("textarea");
        ta.value = text;
        ta.setAttribute("readonly", "");
        ta.style.cssText = "position:fixed;top:0;left:0;opacity:0";
        document.body.appendChild(ta);
        ta.select();
        var ok = false;
        try { ok = document.execCommand("copy"); } catch (e) { ok = false; }
        ta.remove();
        (ok ? resolve : reject)();
      });
    }
    if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(text).catch(legacy);
    return legacy();
  }
  function initCodeCopy() {
    var names = { python: "Python", text: "출력", keras: "Keras", pytorch: "PyTorch" };
    var icon = '<svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true"><rect x="9" y="9" width="11" height="11" rx="2" fill="none" stroke="currentColor" stroke-width="2"/><path d="M5 15V6a2 2 0 0 1 2-2h9" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>';
    document.querySelectorAll(".code[data-lang]").forEach(function (box) {
      var pre = box.querySelector("pre");
      if (!pre) return;
      var lang = box.getAttribute("data-lang");
      var what = lang === "text" ? "출력" : "코드";
      var bar = document.createElement("div");
      bar.className = "code__bar";
      bar.innerHTML = '<span class="code__lang">' + (names[lang] || lang) + "</span>" +
        '<button type="button" class="code__copy" aria-label="' + what + ' 복사">' + icon + '<span class="code__copytext">복사</span></button>';
      box.insertBefore(bar, box.firstChild);
      var btn = bar.querySelector("button"), label = bar.querySelector(".code__copytext"), timer = null;
      btn.addEventListener("click", function () {
        copyText(pre.textContent.replace(/\n$/, "")).then(function () {
          label.textContent = "복사됨";
          btn.classList.add("is-done");
        }, function () {
          label.textContent = "복사하지 못했습니다";
        }).then(function () {
          clearTimeout(timer);
          timer = setTimeout(function () { label.textContent = "복사"; btn.classList.remove("is-done"); }, 1800);
        });
      });
    });
  }

  document.querySelectorAll(".quiz").forEach(initQuiz);
  initProgress();
  initTheme();
  initMenu();
  initScrollSpy();
  initSearch();
  initReveal();
  initCountUp();
  initScrollChrome();
  initLightbox();
  initPairs();
  initCodeCopy();
})();
