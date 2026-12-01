#!/usr/bin/env python3
"""『AICE Associate 머신러닝 이론 교본』 빌더.

_workspace/ 의 원고(챕터·도해·문제·부록)를 docs/ 의 정적 HTML로 조립한다.
수식($...$, $$...$$)은 빌드할 때 KaTeX로 미리 렌더링하므로 브라우저에서는 CSS와 글꼴만 쓴다.

    python3 scripts/build.py            # 전체
    python3 scripts/build.py --only ch05,exam01
"""

from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import subprocess
import sys

import markdown
from pygments.formatters import HtmlFormatter

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import sitecfg as S  # noqa: E402

MATH_RE = re.compile(r"(`+[^`\n]+?`+)|(\$\$.+?\$\$)|(\$(?!\s)[^$\n]+?(?<!\s)\$)", re.S)


class Math:
    """수식을 자리표시로 바꿔 두었다가 KaTeX 결과로 되돌린다."""

    def __init__(self) -> None:
        self.items: list[dict] = []

    def protect(self, text: str) -> str:
        def repl(m: re.Match) -> str:
            if m.group(1):
                return m.group(1)
            display = bool(m.group(2))
            tex = (m.group(2)[2:-2] if display else m.group(3)[1:-1]).strip()
            self.items.append({"tex": tex, "display": display})
            token = f"@@MATH{len(self.items) - 1}@@"
            return f"\n\n{token}\n\n" if display else token

        chunks = S.FENCE_RE.split(text)
        return "".join(c if i % 2 else MATH_RE.sub(repl, c) for i, c in enumerate(chunks))

    def restore(self, page: str, where: str) -> str:
        if not self.items:
            return page
        res = subprocess.run(
            ["node", str(S.ROOT / "scripts" / "katex_render.js")],
            input=json.dumps(self.items), capture_output=True, text=True, check=True, cwd=S.ROOT,
        )
        rendered = json.loads(res.stdout)
        errors = [f"  ${it['tex']}$ → {r['error']}" for it, r in zip(self.items, rendered) if "error" in r]
        if errors:
            raise SystemExit(f"[{where}] KaTeX 오류 {len(errors)}건\n" + "\n".join(errors))

        def repl(m: re.Match) -> str:
            i = int(m.group(1))
            h = rendered[i]["html"]
            return f'<div class="math-block">{h}</div>' if self.items[i]["display"] else h

        page = re.sub(r"<p>@@MATH(\d+)@@</p>", repl, page)
        return re.sub(r"@@MATH(\d+)@@", repl, page)


LIST_RE = re.compile(r"^(?:[-*]|\d+\.)\s+\S")


def loosen_lists(text: str) -> str:
    """문단 바로 다음 줄에서 시작하는 목록 앞에 빈 줄을 넣는다(python-markdown은 빈 줄이 없으면 목록으로 보지 않는다)."""
    out: list[str] = []
    chunks = S.FENCE_RE.split(text)
    for i, chunk in enumerate(chunks):
        if i % 2:
            out.append(chunk)
            continue
        lines = chunk.split("\n")
        for j, line in enumerate(lines):
            prev = lines[j - 1] if j else ""
            if (LIST_RE.match(line) and prev.strip() and not LIST_RE.match(prev.lstrip())
                    and not prev.startswith((" ", "\t", "|", ">", "#", "<", ":::"))):
                lines[j] = "\n" + line
        out.append("\n".join(lines))
    return "".join(out)


def md(text: str) -> str:
    return markdown.markdown(
        loosen_lists(text),
        extensions=["fenced_code", "codehilite", "tables", "md_in_html", "toc", "sane_lists"],
        extension_configs={"codehilite": {"guess_lang": False, "css_class": "code"}, "toc": {"slugify": slug}},
    )


def md_inline(text: str) -> str:
    out = md(text).strip()
    return re.sub(r"^<p>(.*)</p>$", r"\1", out, flags=re.S) if out.count("<p>") == 1 else out


def slug(value: str, sep: str = "-") -> str:
    value = re.sub(r"@@MATH\d+@@", "", value)
    return re.sub(r"[^\w가-힣]+", sep, value).strip(sep).lower() or "sec"


def callouts(text: str) -> str:
    out, depth = [], 0
    for line in text.split("\n"):
        m = S.CALLOUT_OPEN_RE.match(line)
        if m and m.group(1) in S.CALLOUTS:
            kind, title = m.group(1), m.group(2).strip()
            out += ["", f'<div class="callout callout--{kind}" markdown="1">',
                    f'<p class="callout__title"><span class="badge badge--{kind}">{S.CALLOUTS[kind]}</span> '
                    f"{html.escape(title, quote=False)}</p>", ""]
            depth += 1
        elif line.strip() == ":::" and depth:
            out += ["", "</div>", ""]
            depth -= 1
        else:
            out.append(line)
    return "\n".join(out)


def figures(text: str, chapter_no: str | None) -> str:
    n = 0

    def repl(m: re.Match) -> str:
        nonlocal n
        n += 1
        fid, cap = m.group(1), m.group(2)
        src = S.DIAGRAMS / f"{fid}.svg"
        label = f"그림 {int(chapter_no)}.{n}" if chapter_no else f"그림 {n}"
        if not src.exists():
            return f'\n\n<figure class="diagram diagram--missing" id="fig-{fid}"><p>도해 준비 중: {fid}</p></figure>\n\n'
        alt = re.search(r"<title>(.*?)</title>", src.read_text(encoding="utf-8"), re.S)
        return (f'\n\n<figure class="diagram" id="fig-{fid}"><img src="diagrams/{fid}.svg" loading="lazy" '
                f'alt="{html.escape(alt.group(1).strip() if alt else cap)}">'
                f'<figcaption><span class="fig-no">{label}</span> {cap}</figcaption></figure>\n\n')

    return S.DIAGRAM_RE.sub(repl, text)


def render_body(text: str, math: Math, chapter_no: str | None = None) -> str:
    return md(figures(callouts(math.protect(text)), chapter_no))


def render_quiz(key: str, text: str, math: Math) -> str:
    intro, items = S.parse_quiz(math.protect(text))
    out = [f'<section class="quiz" data-quiz="{key}">']
    if intro:
        out.append(f'<div class="quiz__intro">{md(intro)}</div>')
    out.append('<p class="quiz__score" data-score hidden></p>')
    for it in items:
        if it["errors"]:
            raise SystemExit(f"[{key} {it['id']}] " + "; ".join(it["errors"]))
        kind = S.QUIZ_TYPES[it["type"]]
        attrs = f'data-type="{kind}" data-qid="{it["id"]}"'
        if kind == "mc":
            attrs += f' data-answer="{it["answer"]}"'
        elif kind == "num":
            attrs += f' data-answer="{it["answer"]}" data-tol="{it["tol"]}"'
        out.append(f'<article class="q" id="{key}-{it["id"].lower()}" {attrs}>')
        out.append(f'<h3 class="q__title"><span class="badge badge--q">{it["type"]}</span> '
                   f'{it["id"]}. {md_inline(it["title"])} <span class="q__mark" aria-live="polite"></span></h3>')
        out.append(f'<div class="q__body">{md(it["body"])}</div>')
        if kind == "mc":
            out.append('<ol class="q__options">')
            for n, opt in enumerate(it["options"], start=1):
                out.append(f'<li><button type="button" class="opt" data-n="{n}"><span class="opt__n">{n}</span>'
                           f'<span class="opt__t">{md_inline(opt)}</span></button></li>')
            out.append("</ol>")
            answer = f'{it["answer"]}번'
        elif kind == "num":
            out.append('<div class="q__input"><label>답 <input type="text" inputmode="decimal" autocomplete="off"></label>'
                       '<button type="button" class="btn" data-act="check">확인</button>'
                       '<button type="button" class="btn btn--ghost" data-act="reveal">풀이 보기</button></div>')
            answer = it["answer"]
        else:
            out.append('<div class="q__input"><button type="button" class="btn" data-act="reveal">모범 답안 보기</button></div>')
            answer = md_inline(it["answer"])
        out.append(f'<div class="q__explain" hidden><p class="q__answer"><span class="badge badge--answer">정답</span> {answer}</p>'
                   f'{md(it["explain"])}')
        if kind == "open":
            out.append('<div class="q__self">스스로 채점: <button type="button" class="btn" data-act="self-ok">맞게 썼다</button>'
                       '<button type="button" class="btn btn--ghost" data-act="self-ng">다시 볼 것</button></div>')
        out.append("</div></article>")
    out.append('<p class="quiz__tools"><button type="button" class="btn btn--ghost" data-act="reset">이 페이지의 풀이 기록 지우기</button></p>')
    out.append("</section>")
    return "\n".join(out)


DL_RE = re.compile(r"dl4aice\s+Ch(0[1-8])")
SKIP_TAGS = ("a", "code", "pre", "annotation", "button", "h1", "h2", "h3")


def link_dl4aice(doc: str) -> str:
    """본문의 "dl4aice Ch05" 표기를 dl4aice 사이트의 해당 챕터 링크로 바꾼다(이미 링크·코드·제목·보기 버튼 안이면 그대로 둔다)."""
    out, depth = [], 0
    for part in re.split(r"(<[^>]+>)", doc):
        if part.startswith("<"):
            m = re.match(r"<(/?)([a-zA-Z0-9]+)", part)
            if m and m.group(2).lower() in SKIP_TAGS and not part.endswith("/>"):
                depth += -1 if m.group(1) else 1
            out.append(part)
        elif depth <= 0:
            out.append(DL_RE.sub(lambda m: f'<a class="dl" href="{S.DL4AICE_URL}ch{m.group(1)}.html">dl4aice Ch{m.group(1)}</a>', part))
        else:
            out.append(part)
    return "".join(out)


def page(title: str, body: str, nav: dict, key: str, count: int = 0) -> str:
    body = link_dl4aice(body)
    def link(item, cls, word):
        if not item:
            return f'<span class="{cls} is-empty"></span>'
        return (f'<a class="{cls}" href="{item["href"]}"><span class="pager__word">{word}</span>'
                f'<span class="pager__title">{html.escape(item["label"])}</span></a>')

    prev, nxt = nav.get("prev"), nav.get("next")
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} · {S.BOOK_TITLE}</title>
<link rel="stylesheet" href="assets/katex/katex.min.css">
<link rel="stylesheet" href="assets/style.css">
</head>
<body data-page="{key}" data-qcount="{count}">
<header class="masthead">
  <a class="masthead__title" href="index.html">{S.BOOK_TITLE}</a>
  <nav class="masthead__nav" aria-label="페이지 이동">
    {f'<a href="{prev["href"]}">이전</a>' if prev else ''}
    <a href="index.html">목차</a>
    {f'<a href="{nxt["href"]}">다음</a>' if nxt else ''}
  </nav>
</header>
<main class="sheet">
{body}
<nav class="pager" aria-label="이전·다음 페이지">
  {link(prev, "pager__prev", "이전")}
  {link(nxt, "pager__next", "다음")}
</nav>
</main>
<footer class="colophon">Claude Code가 만든 비공인 학습 자료입니다. 전문가 검수를 거치지 않았으니 보조 교재로 사용해 주세요.</footer>
<script src="assets/app.js"></script>
</body>
</html>
"""


def section_list(body_html: str) -> str:
    heads = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body_html, re.S)
    if len(heads) < 2:
        return ""
    lis = "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in heads)
    return f'<nav class="secnav" aria-label="이 페이지의 절"><p class="secnav__title">이 페이지의 절</p><ol>{lis}</ol></nav>'


def build_chapter(key: str, nav: dict) -> dict | None:
    src = S.CHAPTERS / f"{key}.md"
    if not src.exists():
        return None
    meta, text = S.read_source(src)
    no = key[2:]
    math = Math()
    text = re.sub(r"\A\s*# .*\n", "", text, count=1)
    body = render_body(text, math, no)
    objectives = "".join(f"<li>{md_inline(math.protect(o))}</li>" for o in meta.get("objectives", []))
    bridge = meta.get("dl4aice", "")
    head = (f'<header class="chapter-head"><p class="eyebrow">Ch{no} · {html.escape(meta.get("part", ""))}</p>'
            f'<h1>{html.escape(meta.get("title", key))}</h1>'
            f'<div class="objectives"><p class="objectives__title">학습 목표</p><ol>{objectives}</ol></div>'
            + (f'<p class="bridge"><span class="badge badge--link">딥러닝 과정과의 연결</span> {md_inline(math.protect(bridge))}</p>' if bridge else "")
            + "</header>")
    quiz_src = S.QUIZZES / f"{key}.md"
    quiz, count = "", 0
    if quiz_src.exists():
        qtext = S.read_source(quiz_src)[1]
        count = len(S.parse_quiz(qtext)[1])
        quiz = f'<h2 id="quiz">개념 확인 문제</h2>\n{render_quiz(key, qtext, math)}'
    body = body + quiz
    out = page(f'Ch{no} {meta.get("title", key)}', head + section_list(body) + f'<article class="prose">{body}</article>', nav, key, count)
    (S.OUT / f"{key}.html").write_text(math.restore(out, key), encoding="utf-8")
    return {"title": meta.get("title", key), "bridge": bridge, "count": count, "objectives": meta.get("objectives", [])}


def build_extra(key: str, label: str, kind: str, nav: dict) -> dict | None:
    src = (S.QUIZZES if kind == "exam" else S.PAGES) / f"{key}.md"
    if not src.exists():
        return None
    meta, text = S.read_source(src)
    math = Math()
    count = 0
    if kind == "exam":
        count = len(S.parse_quiz(text)[1])
        body = render_quiz(key, text, math)
    else:
        text = re.sub(r"\A\s*# .*\n", "", text, count=1)
        body = render_body(text, math)
        body = section_list(body) + f'<article class="prose">{body}</article>'
    head = f'<header class="chapter-head"><p class="eyebrow">{"종합 점검" if kind == "exam" else "안내" if key == "bridge" else "부록"}</p><h1>{html.escape(meta.get("title", label))}</h1></header>'
    out = page(label, head + body, nav, key, count)
    (S.OUT / f"{key}.html").write_text(math.restore(out, key), encoding="utf-8")
    return {"title": meta.get("title", label), "count": count}


def build_index(infos: dict) -> None:
    math = Math()
    rows = []
    for part, keys in S.PARTS:
        lis = []
        for k in keys:
            info = infos.get(k)
            if not info:
                continue
            lis.append(f'<li class="toc__item" data-key="{k}" data-qcount="{info["count"]}"><a href="{k}.html">'
                       f'<span class="toc__no">Ch{k[2:]}</span><span class="toc__title">{html.escape(info["title"])}</span></a>'
                       f'<span class="toc__bridge">{md_inline(math.protect(info["bridge"]))}</span>'
                       f'<span class="toc__progress" data-progress></span></li>')
        if lis:
            rows.append(f'<section class="toc__part"><h2>{part}</h2><ul>{"".join(lis)}</ul></section>')
    extra = []
    for k, label, kind in S.EXTRAS:
        info = infos.get(k)
        if info:
            extra.append(f'<li class="toc__item" data-key="{k}" data-qcount="{info["count"]}"><a href="{k}.html">'
                         f'<span class="toc__title">{html.escape(label)}</span></a>'
                         f'<span class="toc__progress" data-progress></span></li>')
    if extra:
        rows.append(f'<section class="toc__part"><h2>점검과 부록</h2><ul>{"".join(extra)}</ul></section>')
    intro_src = S.PAGES / "index.md"
    intro = render_body(S.read_source(intro_src)[1], math) if intro_src.exists() else ""
    body = (f'<header class="cover"><p class="eyebrow">AICE Associate · 선행 과정</p><h1>{S.BOOK_TITLE}</h1>'
            f'<p class="cover__sub">{S.BOOK_SUB}</p></header>'
            f'<article class="prose">{intro}</article><div class="toc">{"".join(rows)}</div>')
    out = page("목차", body, {}, "index")
    (S.OUT / "index.html").write_text(math.restore(out, "index"), encoding="utf-8")


def copy_assets() -> None:
    a = S.OUT / "assets"
    (a / "katex" / "fonts").mkdir(parents=True, exist_ok=True)
    kdist = S.ROOT / "node_modules" / "katex" / "dist"
    shutil.copy(kdist / "katex.min.css", a / "katex" / "katex.min.css")
    for f in (kdist / "fonts").glob("*.woff2"):
        shutil.copy(f, a / "katex" / "fonts" / f.name)
    css = (S.ROOT / "assets" / "style.css").read_text(encoding="utf-8")
    css += "\n/* ---------- 코드 색 (Pygments) ---------- */\n" + HtmlFormatter(style="github-dark").get_style_defs(".code")
    (a / "style.css").write_text(css, encoding="utf-8")
    shutil.copy(S.ROOT / "assets" / "app.js", a / "app.js")
    d = S.OUT / "diagrams"
    d.mkdir(exist_ok=True)
    for f in S.DIAGRAMS.glob("*.svg"):
        shutil.copy(f, d / f.name)
    (S.OUT / ".nojekyll").write_text("")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    args = ap.parse_args()
    only = {k for k in args.only.split(",") if k}
    S.OUT.mkdir(exist_ok=True)
    copy_assets()

    order = [(k, None, "chapter") for k in S.CHAPTER_KEYS] + list(S.EXTRAS)
    exists = []
    for k, label, kind in order:
        src = {"chapter": S.CHAPTERS, "exam": S.QUIZZES, "page": S.PAGES}[kind] / f"{k}.md"
        if src.exists():
            meta = S.read_source(src)[0]
            exists.append((k, label or f'Ch{k[2:]} {meta.get("title", k)}', kind))
    navs = {}
    for i, (k, label, kind) in enumerate(exists):
        navs[k] = {
            "prev": {"href": f"{exists[i - 1][0]}.html", "label": exists[i - 1][1]} if i else {"href": "index.html", "label": "목차"},
            "next": {"href": f"{exists[i + 1][0]}.html", "label": exists[i + 1][1]} if i + 1 < len(exists) else None,
        }
    infos = {}
    for k, label, kind in exists:
        if only and k not in only:
            # 목차에 필요한 정보만 읽는다
            src = {"chapter": S.CHAPTERS, "exam": S.QUIZZES, "page": S.PAGES}[kind] / f"{k}.md"
            meta = S.read_source(src)[0]
            q = S.QUIZZES / f"{k}.md"
            infos[k] = {"title": meta.get("title", label), "bridge": meta.get("dl4aice", ""),
                        "count": len(S.parse_quiz(q.read_text(encoding="utf-8"))[1]) if q.exists() else 0}
            continue
        infos[k] = build_chapter(k, navs[k]) if kind == "chapter" else build_extra(k, label, kind, navs[k])
        print(f"built {k}.html")
    build_index(infos)
    print(f"built index.html ({len(exists)} pages)")


if __name__ == "__main__":
    main()
