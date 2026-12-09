/* 발표 슬라이드: 한 장씩 넘기기, 장 목록, 경과 시간, 전체 화면. */
(function () {
  "use strict";
  var slides = Array.prototype.slice.call(document.querySelectorAll(".slide"));
  if (!slides.length) return;
  var cur = 0;
  var elCur = document.querySelector("[data-cur]");
  var list = document.querySelector(".deck__list");
  var listBtn = document.querySelector('[data-act="list"]');
  var prevBtn = document.querySelector('[data-act="prev"]');
  var nextBtn = document.querySelector('[data-act="next"]');

  function show(i, fromHash) {
    cur = Math.max(0, Math.min(slides.length - 1, i));
    slides.forEach(function (s, k) { s.classList.toggle("is-on", k === cur); });
    slides[cur].scrollTop = 0;
    elCur.textContent = cur + 1;
    prevBtn.disabled = cur === 0;
    nextBtn.disabled = cur === slides.length - 1;
    list.querySelectorAll("a").forEach(function (a, k) {
      if (k === cur) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current");
    });
    if (!fromHash) { try { history.replaceState(null, "", "#" + (cur + 1)); } catch (e) { /* file:// 에서 막히면 주소는 그대로 둔다 */ } }
  }
  function fromHash() {
    var n = parseInt(location.hash.slice(1), 10);
    show(isNaN(n) ? 0 : n - 1, true);
  }

  // 장 목록
  var ol = list.querySelector("ol");
  slides.forEach(function (s, k) {
    var li = document.createElement("li");
    var a = document.createElement("a");
    a.href = "#" + (k + 1);
    a.textContent = s.getAttribute("data-title") || (k + 1) + "쪽";
    if (s.classList.contains("slide--section")) li.className = "is-section";
    a.addEventListener("click", function (ev) { ev.preventDefault(); show(k); toggleList(false); });
    li.appendChild(a);
    ol.appendChild(li);
  });
  function toggleList(open) {
    var on = open === undefined ? list.hidden : open;
    list.hidden = !on;
    listBtn.setAttribute("aria-expanded", on ? "true" : "false");
  }

  // 경과 시간
  var elTimer = document.querySelector("[data-timer]");
  var elapsed = 0, running = true, last = Date.now();
  setInterval(function () {
    var now = Date.now();
    if (running) elapsed += now - last;
    last = now;
    var sec = Math.floor(elapsed / 1000);
    elTimer.textContent = String(Math.floor(sec / 60)).padStart(2, "0") + ":" + String(sec % 60).padStart(2, "0");
    elTimer.parentNode.classList.toggle("is-paused", !running);
  }, 250);

  function toggleFull() {
    var d = document, el = d.documentElement;
    if (d.fullscreenElement) { if (d.exitFullscreen) d.exitFullscreen(); }
    else if (el.requestFullscreen) { el.requestFullscreen().catch(function () { /* 허용되지 않으면 그대로 둔다 */ }); }
  }
  function toggleTheme() {
    var root = document.documentElement;
    var dark = root.getAttribute("data-theme")
      ? root.getAttribute("data-theme") === "dark"
      : window.matchMedia("(prefers-color-scheme: dark)").matches;
    var next = dark ? "light" : "dark";
    root.setAttribute("data-theme", next);
    try { localStorage.setItem("ml4aice:theme", next); } catch (e) { /* 저장 불가 환경 */ }
  }

  document.addEventListener("click", function (ev) {
    var btn = ev.target.closest("[data-act]");
    if (!btn) {
      if (!list.hidden && !ev.target.closest(".deck__list")) toggleList(false);
      return;
    }
    var act = btn.getAttribute("data-act");
    if (act === "prev") show(cur - 1);
    else if (act === "next") show(cur + 1);
    else if (act === "list") toggleList();
    else if (act === "full") toggleFull();
    else if (act === "theme") toggleTheme();
    else if (act === "timer") running = !running;
  });
  document.addEventListener("keydown", function (ev) {
    if (ev.altKey || ev.ctrlKey || ev.metaKey) return;
    var k = ev.key;
    if (k === "ArrowRight" || k === "PageDown" || k === " " || k === "Enter") { ev.preventDefault(); show(cur + 1); }
    else if (k === "ArrowLeft" || k === "PageUp" || k === "Backspace") { ev.preventDefault(); show(cur - 1); }
    else if (k === "Home") show(0);
    else if (k === "End") show(slides.length - 1);
    else if (k === "l" || k === "L") toggleList();
    else if (k === "f" || k === "F") toggleFull();
    else if (k === "t" || k === "T") running = !running;
    else if (k === "r" || k === "R") { elapsed = 0; }
    else if (k === "Escape") toggleList(false);
  });
  // 손가락으로 좌우로 밀어 넘기기
  var x0 = null;
  document.addEventListener("touchstart", function (ev) { x0 = ev.touches[0].clientX; }, { passive: true });
  document.addEventListener("touchend", function (ev) {
    if (x0 === null) return;
    var dx = ev.changedTouches[0].clientX - x0;
    x0 = null;
    if (Math.abs(dx) > 60) show(cur + (dx < 0 ? 1 : -1));
  }, { passive: true });
  window.addEventListener("hashchange", fromHash);
  fromHash();
})();
