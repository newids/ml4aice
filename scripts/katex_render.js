// stdin: [{tex, display}] JSON → stdout: [{html} | {error}] JSON
const katex = require("katex");
let buf = "";
process.stdin.on("data", (d) => (buf += d));
process.stdin.on("end", () => {
  const out = JSON.parse(buf).map(({ tex, display }) => {
    try {
      return {
        html: katex.renderToString(tex, {
          displayMode: !!display,
          throwOnError: true,
          strict: "ignore",
          output: "htmlAndMathml",
        }),
      };
    } catch (e) {
      return { error: String(e.message || e) };
    }
  });
  process.stdout.write(JSON.stringify(out));
});
