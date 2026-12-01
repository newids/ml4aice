// docs/ 의 모든 페이지를 브라우저로 열어 콘솔 오류, 깨진 그림, 수식 렌더링, 문제 채점 동작을 확인한다.
//   node scripts/e2e.js
const { chromium } = require("playwright");
const fs = require("fs");
const path = require("path");

(async () => {
  const docs = path.resolve(__dirname, "..", "docs");
  const pages = fs.readdirSync(docs).filter((f) => f.endsWith(".html")).sort();
  const browser = await chromium.launch();
  const fails = [];
  for (const name of pages) {
    const ctx = await browser.newContext({ viewport: { width: 1100, height: 900 } });
    const page = await ctx.newPage();
    const errs = [];
    page.on("console", (m) => m.type() === "error" && errs.push(m.text()));
    page.on("pageerror", (e) => errs.push(String(e)));
    page.on("requestfailed", (r) => errs.push("요청 실패 " + r.url()));
    await page.goto("file://" + path.join(docs, name));
    await page.evaluate(async () => {
      document.querySelectorAll("img").forEach((i) => (i.loading = "eager"));
      await Promise.all([...document.images].map((i) => i.complete || new Promise((r) => (i.onload = i.onerror = r))));
    });
    const info = await page.evaluate(() => ({
      broken: [...document.images].filter((i) => !i.naturalWidth).map((i) => i.getAttribute("src")),
      katexErr: document.querySelectorAll(".katex-error").length,
      wide: [...document.querySelectorAll(".prose > *, .q")].filter((e) => e.scrollWidth > e.clientWidth + 2 &&
        !e.matches(".math-block, .code, table")).length,
      overflow: document.documentElement.scrollWidth > window.innerWidth + 1,
      q: document.querySelectorAll(".q").length,
    }));
    if (info.broken.length) errs.push("깨진 그림 " + info.broken.join(", "));
    if (info.katexErr) errs.push("수식 오류 표시 " + info.katexErr);
    if (info.overflow) errs.push("가로로 넘침(1100px)");

    if (info.q) {
      // 모든 문항에 정답을 넣어 채점이 전부 '맞음'이 되는지 확인한다
      const total = await page.evaluate(() => {
        document.querySelectorAll(".q").forEach((q) => {
          const t = q.dataset.type;
          if (t === "mc") q.querySelector(`.opt[data-n="${q.dataset.answer}"]`).click();
          else if (t === "num") { q.querySelector("input").value = q.dataset.answer; q.querySelector('[data-act="check"]').click(); }
          else { q.querySelector('[data-act="reveal"]').click(); q.querySelector('[data-act="self-ok"]').click(); }
        });
        return [document.querySelectorAll(".q").length, document.querySelectorAll(".q.is-ok").length,
          document.querySelector("[data-score]").textContent];
      });
      if (total[0] !== total[1]) errs.push(`정답 입력 후 맞음 ${total[1]}/${total[0]}`);
      await page.reload();
      const kept = await page.evaluate(() => document.querySelectorAll(".q.is-ok").length);
      if (kept !== total[0]) errs.push("새로 고침 뒤 기록이 유지되지 않음");
      await page.click('[data-act="reset"]');
      const left = await page.evaluate(() => document.querySelectorAll(".q.is-ok, .q.is-ng").length);
      if (left) errs.push("기록 지우기가 동작하지 않음");
    }
    // 좁은 화면에서 가로 넘침 확인
    await page.setViewportSize({ width: 390, height: 800 });
    if (await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1)) errs.push("가로로 넘침(390px)");
    console.log(`${errs.length ? "FAIL" : "ok  "} ${name}${info.q ? ` (문항 ${info.q})` : ""}`);
    errs.forEach((e) => console.log("     - " + e));
    if (errs.length) fails.push(name);
    await ctx.close();
  }
  await browser.close();
  console.log(fails.length ? `실패 ${fails.length}쪽` : `전체 ${pages.length}쪽 통과`);
  process.exit(fails.length ? 1 : 0);
})();
