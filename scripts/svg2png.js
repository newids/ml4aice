// SVG 도해를 PNG로 찍어 눈으로 확인한다: node scripts/svg2png.js in.svg out.png
const { chromium } = require("playwright");
const fs = require("fs");
const path = require("path");
(async () => {
  const [, , src, out] = process.argv;
  const svg = fs.readFileSync(src, "utf8");
  const m = svg.match(/viewBox="0 0 (\d+) (\d+)"/);
  const [w, h] = m ? [+m[1], +m[2]] : [800, 450];
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: w, height: h } });
  await page.setContent(`<body style="margin:0">${svg.replace(/<\?xml.*?\?>/, "")}</body>`);
  await page.screenshot({ path: path.resolve(out) });
  await browser.close();
})();
