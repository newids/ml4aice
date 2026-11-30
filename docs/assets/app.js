/* 문제 채점과 풀이 기록. 기록은 이 브라우저의 localStorage에만 남는다. */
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

  function initToc() {
    document.querySelectorAll(".toc__item").forEach(function (li) {
      var total = parseInt(li.dataset.qcount, 10) || 0;
      var el = li.querySelector("[data-progress]");
      if (!total) return;
      var state = load(li.dataset.key), done = 0, ok = 0;
      Object.keys(state).forEach(function (k) { done += 1; if (state[k] === "ok") ok += 1; });
      el.textContent = done ? "문제 " + done + "/" + total + " · 맞음 " + ok : "문제 " + total + "문항";
      el.classList.toggle("is-done", done >= total);
    });
  }

  document.querySelectorAll(".quiz").forEach(initQuiz);
  initToc();
})();
