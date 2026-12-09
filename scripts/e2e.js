// docs/ 의 모든 페이지를 브라우저로 열어 콘솔 오류, 깨진 그림, 수식 렌더링, 문제 채점 동작을 확인한다.
//   node scripts/e2e.js
const { chromium } = require("playwright");
const fs = require("fs");
const path = require("path");

(async () => {
  const docs = path.resolve(__dirname, "..", "docs");
  const only = process.argv.slice(2);      // 예: node scripts/e2e.js slides05.html ch05.html
  const pages = fs.readdirSync(docs).filter((f) => f.endsWith(".html") && (!only.length || only.includes(f))).sort();
  const browser = await chromium.launch();
  const fails = [];
  for (const name of pages) {
    const ctx = await browser.newContext({ viewport: { width: 1100, height: 900 } });
    const page = await ctx.newPage();
    const errs = [];
    page.on("console", (m) => m.type() === "error" && !/fonts\.g|ERR_|Failed to load resource/.test(m.text()) && errs.push(m.text()));
    page.on("pageerror", (e) => errs.push(String(e)));
    // 제목 글꼴(Google Fonts)은 오프라인에서 시스템 글꼴로 대신하므로 실패해도 오류로 보지 않는다
    const FONT_HOST = /fonts\.(googleapis|gstatic)\.com/;
    page.on("requestfailed", (r) => FONT_HOST.test(r.url()) || errs.push("요청 실패 " + r.url()));
    await page.goto("file://" + path.join(docs, name));
    if (await page.$("body.deck")) {
      // 발표 슬라이드: 넘기기, 장 목록, 그림, 그리고 1280x720 화면에서 한 장이 넘치지 않는지
      await page.setViewportSize({ width: 1280, height: 720 });
      await page.waitForTimeout(150);
      const deck = await page.evaluate(async () => {
        const slides = [...document.querySelectorAll(".slide")];
        const over = [];
        document.querySelectorAll("img").forEach((i) => (i.loading = "eager"));
        await Promise.all([...document.images].map((i) => i.complete || new Promise((r) => { i.onload = i.onerror = r; setTimeout(r, 5000); })));
        for (let k = 0; k < slides.length; k += 1) {
          location.hash = "#" + (k + 1);
          await new Promise((r) => setTimeout(r, 25));
          const s = slides[k];
          if (!s.classList.contains("is-on")) over.push(`${k + 1}쪽이 표시되지 않음`);
          if (s.scrollHeight > s.clientHeight + 2) over.push(`${k + 1}쪽 "${s.dataset.title}" 세로로 ${s.scrollHeight - s.clientHeight}px 넘침`);
          const wide = [...s.querySelectorAll("table, .code, .math-block, img")].find((e) => e.getBoundingClientRect().right > window.innerWidth + 1 || e.scrollWidth > e.clientWidth + 2);
          if (wide) over.push(`${k + 1}쪽 "${s.dataset.title}" 가로로 넘치는 ${wide.tagName.toLowerCase()}`);
        }
        return { n: slides.length, over, broken: [...document.images].filter((i) => !i.naturalWidth).map((i) => i.getAttribute("src")),
          katexErr: document.querySelectorAll(".katex-error").length, list: document.querySelectorAll(".deck__list li").length };
      });
      deck.over.forEach((o) => errs.push(o));
      if (deck.broken.length) errs.push("깨진 그림 " + deck.broken.join(", "));
      if (deck.katexErr) errs.push("수식 오류 표시 " + deck.katexErr);
      if (deck.list !== deck.n) errs.push("장 목록 수가 장 수와 다름");
      await page.evaluate(() => { location.hash = "#1"; });
      await page.keyboard.press("ArrowRight");
      const cur = await page.evaluate(() => document.querySelector("[data-cur]").textContent);
      if (deck.n > 1 && cur !== "2") errs.push("화살표로 다음 장으로 넘어가지 않음");
      console.log(`${errs.length ? "FAIL" : "ok  "} ${name} (${deck.n}장)`);
      errs.forEach((e) => console.log("     - " + e));
      if (errs.length) fails.push(name);
      await ctx.close();
      continue;
    }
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
    // 검색: 색인을 읽어 결과가 나오는지
    await page.fill(".search__input", "기울기");
    await page.waitForSelector(".search__item", { timeout: 5000 }).catch(() => errs.push("검색 결과가 나오지 않음"));
    await page.keyboard.press("Escape");
    // 화면 모드: 단추를 누르면 바뀌고 새로 고침 뒤에도 유지되는지
    await page.click('[data-act="theme"]');
    await page.waitForFunction(() => document.documentElement.hasAttribute("data-theme"), null, { timeout: 15000 }).catch(() => {});
    const theme = await page.evaluate(() => document.documentElement.getAttribute("data-theme"));
    await page.reload();
    if (theme !== "dark" || (await page.evaluate(() => document.documentElement.getAttribute("data-theme"))) !== "dark") errs.push("화면 모드가 유지되지 않음");
    // 어두운 화면에서 본문 글자 대비(4.5:1 이상)
    const ratio = await page.evaluate(() => {
      const lum = (c) => { const v = c.match(/[\d.]+/g).slice(0, 3).map((x) => { x /= 255; return x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4; }); return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
      const a = lum(getComputedStyle(document.body).color), b = lum(getComputedStyle(document.body).backgroundColor);
      return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
    });
    if (ratio < 4.5) errs.push("어두운 화면 본문 대비 " + ratio.toFixed(2));
    // 효과: 맨 아래까지 내려도 숨은 채 남는 요소가 없는지, 도해 크게 보기가 열리고 닫히는지
    await page.evaluate(async () => {
      for (let y = 0; y < document.documentElement.scrollHeight; y += 600) { window.scrollTo(0, y); await new Promise((r) => setTimeout(r, 30)); }
      window.scrollTo(0, document.documentElement.scrollHeight);
      await new Promise((r) => setTimeout(r, 700));
    });
    const hiddenLeft = await page.evaluate(() => [...document.querySelectorAll(".reveal")].filter((e) => getComputedStyle(e).opacity !== "1").length);
    if (hiddenLeft) errs.push("스크롤 뒤에도 보이지 않는 요소 " + hiddenLeft + "개");
    if (!(await page.evaluate(() => document.querySelector(".totop").classList.contains("is-on"))) && (await page.evaluate(() => document.documentElement.scrollHeight > 2000))) errs.push("맨 위로 단추가 나타나지 않음");
    if (await page.$(".diagram img")) {
      await page.evaluate(() => document.querySelector(".diagram img").click());
      if (!(await page.$(".lightbox"))) errs.push("도해 크게 보기가 열리지 않음");
      // 크게 본 그림이 화면의 가로나 세로 중 한쪽을 거의 다 채우는지
      const fill = await page.evaluate(() => {
        const img = document.querySelector(".lightbox img");
        if (!img || !img.naturalWidth) return 1;
        // 나타나는 효과(확대) 도중에도 같은 값이 나오도록 배치 크기(offset)로 잰다
        const r = { width: img.offsetWidth, height: img.offsetHeight }, ratio = img.naturalWidth / img.naturalHeight;
        const w = Math.min(r.width, r.height * ratio), h = w / ratio;   // contain 으로 실제 그려지는 크기
        return Math.max(w / window.innerWidth, h / window.innerHeight);
      });
      if (fill < 0.93) errs.push("크게 본 그림이 화면을 채우지 않음 (" + fill.toFixed(2) + ")");
      await page.keyboard.press("Escape");
      if (await page.$(".lightbox")) errs.push("도해 크게 보기가 닫히지 않음");
    }
    // 코드 블록: 꼬리표와 복사 단추가 블록마다 있고, 누르면 그 블록의 글이 복사되는지
    const codeInfo = await page.evaluate(() => ({
      boxes: document.querySelectorAll(".code[data-lang]").length,
      bars: document.querySelectorAll(".code[data-lang] > .code__bar .code__copy").length,
      untagged: document.querySelectorAll(".code:not([data-lang])").length,
    }));
    if (codeInfo.boxes !== codeInfo.bars) errs.push(`복사 단추 ${codeInfo.bars}/${codeInfo.boxes}`);
    if (codeInfo.untagged) errs.push("종류 표시가 없는 코드 블록 " + codeInfo.untagged);
    if (codeInfo.boxes) {
      const copied = await page.evaluate(async () => {
        const box = document.querySelector(".code[data-lang]");
        let got = null;
        document.addEventListener("copy", () => { got = document.activeElement && document.activeElement.value; }, { once: true });
        const orig = navigator.clipboard && navigator.clipboard.writeText;
        if (orig) navigator.clipboard.writeText = (t) => { got = t; return Promise.resolve(); };
        box.querySelector(".code__copy").click();
        await new Promise((r) => setTimeout(r, 200));
        return { same: got === box.querySelector("pre").textContent.replace(/\n$/, ""), label: box.querySelector(".code__copytext").textContent };
      });
      if (!copied.same || copied.label !== "복사됨") errs.push("코드 복사가 동작하지 않음 (" + copied.label + ")");
    }
    // 부록 C: 보기 단추가 한쪽 코드만 남기고, 새로 고침 뒤에도 유지되는지
    if (await page.$(".pair")) {
      await page.evaluate(() => document.querySelector('.pairbar [data-view="pytorch"]').click());
      const shown = () => page.evaluate(() => ["keras", "pytorch"].map((fw) => getComputedStyle(document.querySelector(`.pair__col[data-fw="${fw}"]`)).display !== "none"));
      const a = await shown();
      if (a[0] || !a[1]) errs.push("PyTorch만 보기가 동작하지 않음");
      await page.reload();
      const b = await shown();
      if (b[0] || !b[1]) errs.push("코드 보기 선택이 유지되지 않음");
      await page.evaluate(() => document.querySelector('.pairbar [data-view="both"]').click());
      const c = await shown();
      if (!c[0] || !c[1]) errs.push("나란히 보기가 동작하지 않음");
    }
    await page.evaluate(() => window.scrollTo(0, 0));
    // 좁은 화면에서 가로 넘침과 목차 서랍 확인
    await page.setViewportSize({ width: 390, height: 800 });
    if (await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1)) errs.push("가로로 넘침(390px)");
    await page.click('[data-act="menu"]');
    await page.waitForTimeout(250);
    if (!(await page.evaluate(() => document.getElementById("sidebar").getBoundingClientRect().left >= 0))) errs.push("좁은 화면에서 목차가 열리지 않음");
    console.log(`${errs.length ? "FAIL" : "ok  "} ${name}${info.q ? ` (문항 ${info.q})` : ""}`);
    errs.forEach((e) => console.log("     - " + e));
    if (errs.length) fails.push(name);
    await ctx.close();
  }
  await browser.close();
  console.log(fails.length ? `실패 ${fails.length}쪽` : `전체 ${pages.length}쪽 통과`);
  process.exit(fails.length ? 1 : 0);
})();
