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
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import PythonLexer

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


FENCE_OPEN_RE = re.compile(r"^```(\w+)[ \t]*$", re.M)


def md(text: str) -> str:
    # 코드 블록마다 종류(python, text 등)를 표시해 둔다. 화면에서 "출력" 꼬리표와 복사 단추가 이 값을 쓴다.
    chunks = S.FENCE_RE.split(loosen_lists(text))
    for i in range(1, len(chunks), 2):
        m = FENCE_OPEN_RE.match(chunks[i])
        if m:
            chunks[i] = f"@@CODELANG{m.group(1)}@@\n\n{chunks[i]}"
    out = markdown.markdown(
        "".join(chunks),
        extensions=["fenced_code", "codehilite", "tables", "md_in_html", "toc", "sane_lists"],
        extension_configs={"codehilite": {"guess_lang": False, "css_class": "code"}, "toc": {"slugify": slug}},
    )
    out = re.sub(r'<p>@@CODELANG(\w+)@@</p>\s*<div class="code">', r'<div class="code" data-lang="\1">', out)
    return re.sub(r"<p>@@CODELANG\w+@@</p>\s*|@@CODELANG\w+@@\s*", "", out)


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


FIG_LABELS: dict[str, str] = {}   # 도해 id → "그림 5.1" (챕터에 실린 순서). 슬라이드에서 같은 번호로 부른다.


def load_fig_labels() -> None:
    for k in S.CHAPTER_KEYS:
        src = S.CHAPTERS / f"{k}.md"
        if src.exists():
            for i, (fid, _) in enumerate(S.DIAGRAM_RE.findall(src.read_text(encoding="utf-8")), start=1):
                FIG_LABELS[fid] = f"그림 {int(k[2:])}.{i}"


def figures(text: str, chapter_no: str | None, use_labels: bool = False) -> str:
    n = 0

    def repl(m: re.Match) -> str:
        nonlocal n
        n += 1
        fid, cap = m.group(1), m.group(2)
        src = S.DIAGRAMS / f"{fid}.svg"
        label = f"그림 {int(chapter_no)}.{n}" if chapter_no else f"그림 {n}"
        if use_labels and fid in FIG_LABELS:
            label = FIG_LABELS[fid]
        if not src.exists():
            return f'\n\n<figure class="diagram diagram--missing" id="fig-{fid}"><p>도해 준비 중: {fid}</p></figure>\n\n'
        svg = src.read_text(encoding="utf-8")
        alt = re.search(r"<title>(.*?)</title>", svg, re.S)
        img = (f'<img src="diagrams/{fid}.svg" loading="lazy" '
               f'alt="{html.escape(alt.group(1).strip() if alt else cap)}">')
        if "<animate" in svg:
            # 움직이는 도해: 움직임 줄이기 설정에서는 <animate>를 뺀 정지 그림(copy_assets가 만든다)을 보여 준다
            img = (f'<picture><source media="(prefers-reduced-motion: reduce)" srcset="diagrams/{fid}.static.svg">'
                   f'{img}</picture>')
        return (f'\n\n<figure class="diagram" id="fig-{fid}">{img}'
                f'<figcaption><span class="fig-no">{label}</span> {cap}</figcaption></figure>\n\n')

    return S.DIAGRAM_RE.sub(repl, text)


def code_html(code: str, lang: str = "python") -> str:
    out = highlight(code.rstrip("\n") + "\n", PythonLexer(), HtmlFormatter(cssclass="code"))
    return out.replace('<div class="code">', f'<div class="code" data-lang="{lang}">', 1)


def render_body(text: str, math: Math, chapter_no: str | None = None, use_labels: bool = False) -> str:
    """본문을 HTML로 바꾼다. `:::pair` 묶음(Keras 코드와 PyTorch 코드)은 나란히 놓는 상자로 만든다."""
    pairs: list[str] = []

    def pair(m: re.Match) -> str:
        title, keras, torch_code, note = m.group(1).strip(), m.group(2), m.group(3), m.group(4).strip()
        pairs.append(
            f'<section class="pair"><p class="pair__title">{html.escape(title, quote=False)}</p><div class="pair__cols">'
            f'<div class="pair__col" data-fw="keras"><p class="pair__fw"><span class="badge badge--note">Keras</span> 시험에서 쓰는 코드</p>{code_html(keras, 'keras')}</div>'
            f'<div class="pair__col" data-fw="pytorch"><p class="pair__fw"><span class="badge badge--key">PyTorch</span> 같은 일을 하는 코드</p>{code_html(torch_code, 'pytorch')}</div>'
            f'</div>' + (f'<div class="pair__note">{md(math.protect(note))}</div>' if note else "") + "</section>")
        return f"\n\n@@PAIR{len(pairs) - 1}@@\n\n"

    text = S.PAIR_RE.sub(pair, text)          # 수식 보호보다 먼저: 코드 안의 $ 는 수식이 아니다
    out = md(figures(callouts(math.protect(text)), chapter_no, use_labels))
    return re.sub(r"<p>@@PAIR(\d+)@@</p>", lambda m: pairs[int(m.group(1))], out)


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


SITE: dict = {"items": [], "counts": {}}   # main()이 채운다: 옆 목차에 쓰는 전체 페이지 목록
SEARCH: list[dict] = []                     # 절 단위 검색 색인

ICON = {
    "menu": '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M4 6h16M4 12h16M4 18h16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
    "theme": '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><circle cx="12" cy="12" r="8" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 4a8 8 0 0 0 0 16z" fill="currentColor"/></svg>',
    "search": '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><circle cx="11" cy="11" r="6.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M16 16l4.5 4.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
}


def sidebar(current: str) -> str:
    labels = {k: label for k, label, _ in SITE["items"]}

    def item(k: str, text: str, no: str = "") -> str:
        cur = ' aria-current="page"' if k == current else ""
        return (f'<li><a class="side__link" href="{k}.html" data-key="{k}" data-qcount="{SITE["counts"].get(k, 0)}"{cur}>'
                + (f'<span class="side__no">{no}</span>' if no else "")
                + f'<span class="side__text">{html.escape(text)}</span><span class="side__mark" data-mark></span></a></li>')

    out = ['<ul class="side__list"><li><a class="side__link" href="index.html"'
           + (' aria-current="page"' if current == "index" else "") + '><span class="side__text">표지와 목차</span></a></li></ul>']
    for part, keys in S.PARTS:
        lis = [item(k, re.sub(r"^Ch\d+\s*", "", labels[k]), k[2:]) for k in keys if k in labels]
        if lis:
            out.append(f'<p class="side__part">{part}</p><ul class="side__list">{"".join(lis)}</ul>')
    study = {k for k, _, _ in S.STUDY}
    lis = [item(k, re.sub(r"주차 .*", "주차", label), "") if k.startswith("week") else item(k, label) for k, label, _ in S.STUDY if k in labels]
    if lis:
        out.append(f'<p class="side__part">주간 스터디</p><ul class="side__list side__list--weeks">{"".join(lis)}</ul>')
    lis = [item(k, label) for k, label, _ in S.EXTRAS if k in labels and k not in study]
    if lis:
        out.append(f'<p class="side__part">안내 · 점검 · 부록</p><ul class="side__list">{"".join(lis)}</ul>')
    return "".join(out)


def page(title: str, body: str, nav: dict, key: str, count: int = 0) -> str:
    body = link_dl4aice(body)
    onpage = ""
    m = re.search(r'<nav class="secnav".*?</nav>', body, re.S)
    if m:
        onpage, body = m.group(0), body[: m.start()] + body[m.end():]

    def link(item, cls, word):
        if not item:
            return f'<span class="{cls} is-empty"></span>'
        return (f'<a class="{cls}" href="{item["href"]}"><span class="pager__word">{word}</span>'
                f'<span class="pager__title">{html.escape(item["label"])}</span></a>')

    prev, nxt = nav.get("prev"), nav.get("next")
    pager = (f'<nav class="pager" aria-label="이전·다음 페이지">{link(prev, "pager__prev", "이전")}'
             f'{link(nxt, "pager__next", "다음")}</nav>') if (prev or nxt) else ""
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} · {S.BOOK_TITLE}</title>
<script>try{{var t=localStorage.getItem("ml4aice:theme");if(t)document.documentElement.setAttribute("data-theme",t)}}catch(e){{}}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Serif+KR:wght@600;700&display=swap">
<link rel="stylesheet" href="assets/katex/katex.min.css">
<link rel="stylesheet" href="assets/style.css">
</head>
<body data-page="{key}" data-qcount="{count}" class="{'has-onpage' if onpage else 'no-onpage'}">
<a class="skip" href="#main">본문으로 건너뛰기</a>
<header class="topbar">
  <button type="button" class="iconbtn topbar__menu" data-act="menu" aria-label="전체 목차 열기" aria-expanded="false" aria-controls="sidebar">{ICON["menu"]}</button>
  <a class="topbar__title" href="index.html">{S.BOOK_TITLE}</a>
  <div class="search" role="search">
    <span class="search__icon">{ICON["search"]}</span>
    <input type="search" class="search__input" placeholder="용어나 절 제목으로 찾기" aria-label="교재 안에서 찾기" autocomplete="off">
    <div class="search__results" hidden></div>
  </div>
  <button type="button" class="iconbtn" data-act="theme" aria-label="밝은 화면과 어두운 화면 바꾸기">{ICON["theme"]}</button>
</header>
<div class="layout">
<nav class="sidebar" id="sidebar" aria-label="전체 목차">{sidebar(key)}</nav>
<div class="scrim" data-act="menu-close" hidden></div>
<main class="content" id="main">
{body}
{pager}
<footer class="colophon">Claude Code가 만든 비공인 학습 자료입니다. 전문가 검수를 거치지 않았으니 보조 교재로 사용해 주세요.</footer>
</main>
<aside class="onpage" aria-label="이 페이지의 절">{onpage}</aside>
</div>
<script src="assets/app.js"></script>
</body>
</html>
"""


def index_sections(key: str, page_title: str, body_html: str) -> None:
    """본문을 h2 절 단위로 잘라 검색 색인에 넣는다."""
    parts = re.split(r'<h2 id="([^"]+)">(.*?)</h2>', body_html, flags=re.S)

    def plain(x: str) -> str:
        x = re.sub(r'<div class="code".*?</div>', " ", x, flags=re.S)
        x = re.sub(r"<[^>]+>|@@MATH\d+@@", " ", x)
        return re.sub(r"\s+", " ", html.unescape(x)).strip()

    for i in range(1, len(parts), 3):
        if parts[i] == "quiz":
            continue
        SEARCH.append({"p": key, "c": page_title, "id": parts[i], "h": plain(parts[i + 1]), "x": plain(parts[i + 2])})


def section_list(body_html: str) -> str:
    heads = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body_html, re.S)
    if len(heads) < 2:
        return ""
    lis = "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in heads)
    return f'<nav class="secnav" aria-label="이 페이지의 절"><p class="secnav__title">이 페이지의 절</p><ol>{lis}</ol></nav>'


def week_tag(key: str) -> str:
    for n, _, chapters, exam in S.WEEKS:
        if key in chapters or key == exam:
            return f' · <a class="weektag" href="week{n:02d}.html">스터디 {n}주차</a>'
    return ""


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
    head = (f'<header class="chapter-head"><p class="eyebrow">Ch{no} · {html.escape(meta.get("part", ""))}{week_tag(key)}</p>'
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
    index_sections(key, f'Ch{no} {meta.get("title", key)}', body)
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
        index_sections(key, label, body)
        body = section_list(body) + f'<article class="prose">{body}</article>'
    head = f'<header class="chapter-head"><p class="eyebrow">{"종합 점검" if kind == "exam" else "주간 스터디" if key.startswith(("week", "study")) else "안내" if key == "bridge" else "부록"}</p><h1>{html.escape(meta.get("title", label))}</h1></header>'
    if key.startswith("week") and (S.SLIDES / f"{key}.md").exists():
        head = head.replace("</header>", f'<p class="deck-link"><a class="btn" href="slides{key[4:]}.html">발표 슬라이드 열기</a></p></header>')
    out = page(label, head + body, nav, key, count)
    (S.OUT / f"{key}.html").write_text(math.restore(out, key), encoding="utf-8")
    return {"title": meta.get("title", label), "count": count}


DECK_ICON = {
    "prev": '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "next": '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M9 5l7 7-7 7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>',
}


def build_slides(n: int, title: str) -> bool:
    """주차별 발표 슬라이드(_workspace/slides/weekNN.md)를 한 장씩 넘겨 보는 페이지로 만든다."""
    src = S.SLIDES / f"week{n:02d}.md"
    if not src.exists():
        return False
    meta, text = S.read_source(src)
    math = Math()
    slides = []
    for i, raw in enumerate(S.split_slides(text), start=1):
        body = link_dl4aice(render_body(raw, math, None, use_labels=True))
        body = body.replace(' loading="lazy"', "")   # 숨은 장의 그림도 미리 읽어 두어야 넘길 때 바로 보인다
        first = re.match(r"\s*<h([12])[^>]*>(.*?)</h\1>", body, re.S)
        kind = "section" if (first and first.group(1) == "1") else "content"
        name = re.sub(r"<[^>]+>", "", first.group(2)).strip() if first else f"{i}쪽"
        slides.append(f'<section class="slide slide--{kind}" data-title="{html.escape(name)}" aria-label="{i}쪽">{body}</section>')
    key = f"slides{n:02d}"
    name = meta.get("title", f"{n}주차 {title}")
    doc = f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(name)} 슬라이드 · {S.BOOK_TITLE}</title>
<script>try{{var t=localStorage.getItem("ml4aice:theme");if(t)document.documentElement.setAttribute("data-theme",t)}}catch(e){{}}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Serif+KR:wght@600;700&display=swap">
<link rel="stylesheet" href="assets/katex/katex.min.css">
<link rel="stylesheet" href="assets/style.css">
</head>
<body class="deck" data-page="{key}">
<header class="deck__bar">
  <a class="deck__home" href="week{n:02d}.html" title="이 주차의 진행 자료로">{html.escape(name)}</a>
  <span class="deck__count" aria-live="polite"><span data-cur>1</span> / <span data-total>{len(slides)}</span></span>
  <button type="button" class="deck__btn" data-act="timer" aria-label="경과 시간. 누르면 멈추거나 다시 시작합니다"><span data-timer>00:00</span></button>
  <button type="button" class="deck__btn" data-act="list" aria-expanded="false">장 목록</button>
  <button type="button" class="deck__btn" data-act="theme">화면 모드</button>
  <button type="button" class="deck__btn" data-act="full">전체 화면</button>
</header>
<main class="deck__stage" tabindex="-1">
{chr(10).join(slides)}
</main>
<button type="button" class="deck__nav deck__nav--prev" data-act="prev" aria-label="이전 장">{DECK_ICON["prev"]}</button>
<button type="button" class="deck__nav deck__nav--next" data-act="next" aria-label="다음 장">{DECK_ICON["next"]}</button>
<nav class="deck__list" aria-label="장 목록" hidden><ol></ol></nav>
<p class="deck__help">→ 스페이스: 다음 · ←: 이전 · L: 목록 · F: 전체 화면 · T: 시간 멈춤 · R: 시간 0으로</p>
<script src="assets/slides.js"></script>
</body>
</html>
"""
    (S.OUT / f"{key}.html").write_text(math.restore(doc, key), encoding="utf-8")
    return True


def build_index(infos: dict) -> None:
    math = Math()
    rows = []
    for part, keys in S.PARTS:
        lis = []
        for k in keys:
            info = infos.get(k)
            if not info:
                continue
            lis.append(f'<li class="card" data-key="{k}" data-qcount="{info["count"]}">'
                       f'<p class="card__head"><span class="card__no">Ch{k[2:]}</span><span class="card__progress" data-progress></span></p>'
                       f'<a class="card__title" href="{k}.html">{html.escape(info["title"])}</a>'
                       f'<p class="card__bridge">{md_inline(math.protect(info["bridge"]))}</p></li>')
        if lis:
            rows.append(f'<section class="toc__part"><h2>{part}</h2><ul class="cards">{"".join(lis)}</ul></section>')
    study_keys = {k for k, _, _ in S.STUDY}
    weeks = []
    for k, label, kind in S.STUDY:
        if infos.get(k):
            weeks.append(f'<li class="card card--small" data-key="{k}" data-qcount="0">'
                         f'<a class="card__title" href="{k}.html">{html.escape(label)}</a></li>')
    if weeks:
        rows.insert(0, f'<section class="toc__part"><h2>주간 스터디 ({len(S.WEEKS)}주)</h2><ul class="cards cards--small">{"".join(weeks)}</ul></section>')
    extra = []
    for k, label, kind in S.EXTRAS:
        info = infos.get(k)
        if info and k not in study_keys:
            extra.append(f'<li class="card card--small" data-key="{k}" data-qcount="{info["count"]}">'
                         f'<a class="card__title" href="{k}.html">{html.escape(label)}</a>'
                         f'<span class="card__progress" data-progress></span></li>')
    if extra:
        rows.append(f'<section class="toc__part"><h2>안내 · 점검 · 부록</h2><ul class="cards cards--small">{"".join(extra)}</ul></section>')
    intro_src = S.PAGES / "index.md"
    intro = render_body(S.read_source(intro_src)[1], math) if intro_src.exists() else ""
    chapters = [k for k in S.CHAPTER_KEYS if infos.get(k)]
    quiz_total = sum(i["count"] for i in infos.values() if i)
    first = f"{chapters[0]}.html" if chapters else "#"
    stats = (f'<ul class="stats"><li><strong>{len(chapters)}</strong>챕터</li>'
             f'<li><strong>{len(list(S.DIAGRAMS.glob("*.svg")))}</strong>도해</li>'
             f'<li><strong>{quiz_total}</strong>문항</li>'
             f'<li><strong data-solved>0</strong>푼 문항</li></ul>')
    body = (f'<header class="cover"><p class="eyebrow">AICE Associate · 선행 과정</p><h1>{S.BOOK_TITLE}</h1>'
            f'<p class="cover__sub">{S.BOOK_SUB}</p>'
            f'<p class="cover__actions"><a class="btn btn--lg" href="{first}">Ch01부터 읽기</a>'
            f'<a class="btn btn--ghost btn--lg" href="bridge.html">dl4aice와 이어서 공부하기</a></p>{stats}</header>'
            f'<article class="prose prose--intro">{intro}</article><div class="toc">{"".join(rows)}</div>')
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
    shutil.copy(S.ROOT / "assets" / "slides.js", a / "slides.js")
    d = S.OUT / "diagrams"
    d.mkdir(exist_ok=True)
    for f in S.DIAGRAMS.glob("*.svg"):
        shutil.copy(f, d / f.name)
        svg = f.read_text(encoding="utf-8")
        if "<animate" in svg:
            (d / f"{f.stem}.static.svg").write_text(re.sub(r"<animate\b[^>]*/>", "", svg), encoding="utf-8")
    (S.OUT / ".nojekyll").write_text("")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    args = ap.parse_args()
    only = {k for k in args.only.split(",") if k}
    S.OUT.mkdir(exist_ok=True)
    copy_assets()
    load_fig_labels()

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
    SITE["items"] = exists
    for k, _, _ in exists:
        q = S.QUIZZES / f"{k}.md"
        SITE["counts"][k] = len(S.parse_quiz(S.read_source(q)[1])[1]) if q.exists() else 0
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
    decks = 0
    for n, title, _, _ in S.WEEKS:
        if (not only or f"slides{n:02d}" in only) and build_slides(n, title):
            decks += 1
    if decks:
        print(f"built slides ({decks} decks)")
    build_index(infos)
    if not only:
        (S.OUT / "assets" / "search-index.js").write_text(
            "window.ML4AICE_SEARCH=" + json.dumps(SEARCH, ensure_ascii=False, separators=(",", ":")) + ";", encoding="utf-8")
    print(f"built index.html ({len(exists)} pages)")


if __name__ == "__main__":
    main()
