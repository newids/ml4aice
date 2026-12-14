#!/usr/bin/env python3
"""원고와 산출물 형식 검사.

    python3 scripts/check.py ch05        # 챕터 하나(원고·도해·문제)
    python3 scripts/check.py             # 전체 원고 + docs/ 링크 + CSS 금지 장식

오류가 있으면 종료 코드 1.
"""

from __future__ import annotations

import re
import sys
import xml.dom.minidom

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import sitecfg as S  # noqa: E402

PALETTE = {"#1a2332", "#ffffff", "#2563eb", "#dbeafe", "#f59e0b", "#fef3c7", "#059669", "#d1fae5",
           "#dc2626", "#fee2e2", "#94a3b8", "#64748b", "#cbd5e1", "#e2e8f0", "#f8fafc", "#f1f5f9", "none"}
# 광고 문구·난이도 단정·과장 표현. 걸리면 평범한 설명문으로 고친다.
BANNED = ["쉽죠", "간단합니다", "어렵지 않습니다", "곧 점수", "전부입니다", "끝낸다", "끝냅니다", "마법", "비밀 병기",
          "한 방에", "완벽 정복", "정복", "핵심 중의 핵심", "놀랍게도", "단언컨대", "의 모든 것", "치트키", "꿀팁"]
REQUIRED_H2 = ["핵심 요약"]
MIN_CALLOUT = {"def": 2, "ex": 1, "warn": 1, "link": 1}


def check_text(name: str, text: str, errs: list[str]) -> None:
    plain = S.FENCE_RE.sub("", text)
    for w in BANNED:
        if w in plain:
            errs.append(f"{name}: 금지 표현 '{w}'")
    for ch in "₀₁₂₃₄₅₆₇₈₉ᵢⱼ":
        if ch in plain:
            errs.append(f"{name}: 유니코드 아래첨자 '{ch}' — 수식($x_1$)으로 쓴다")
            break


def check_svg(fid: str, errs: list[str]) -> None:
    path = S.DIAGRAMS / f"{fid}.svg"
    if not path.exists():
        errs.append(f"{fid}.svg: 파일 없음")
        return
    svg = path.read_text(encoding="utf-8")
    try:
        xml.dom.minidom.parseString(svg.encode("utf-8"))
    except Exception as e:  # <img>로 넣으므로 XML 문법이 틀리면 그림이 깨진다
        errs.append(f"{fid}.svg: XML 문법 오류 — {e}")
    if not re.search(r'viewBox="0 0 800 \d+"', svg):
        errs.append(f'{fid}.svg: viewBox="0 0 800 H" 아님')
    if "<title>" not in svg:
        errs.append(f"{fid}.svg: <title> 없음")
    if re.search(r"(xlink:)?href=\"(?!#)|<image|@import|<style|<script|<foreignObject", svg):
        errs.append(f"{fid}.svg: 외부 참조·style·script·foreignObject 금지")
    for tag in re.findall(r"<animate\b[^>]*>", svg):
        if not tag.endswith("/>") or 'attributeName="opacity"' not in tag:
            errs.append(f"{fid}.svg: <animate>는 opacity만 바꾸는 한 줄짜리 닫힌 요소로 쓴다")
    if re.search(r"<(animateTransform|animateMotion|set)\b", svg):
        errs.append(f"{fid}.svg: 움직임은 <animate>의 opacity로만 만든다")
    if re.search(r"linearGradient|radialGradient|filter=", svg):
        errs.append(f"{fid}.svg: 그라데이션·필터 금지")
    for c in set(re.findall(r'(?:fill|stroke|stop-color)="(#[0-9a-fA-F]{3,8}|[a-z]+)"', svg)):
        if c.lower() not in PALETTE and c.lower() not in {"currentcolor", "transparent"}:
            errs.append(f"{fid}.svg: 팔레트 밖 색 {c}")
    for size in re.findall(r'font-size="(\d+(?:\.\d+)?)', svg):
        if float(size) < 11:
            errs.append(f"{fid}.svg: 글자 크기 {size}px (11px 미만 금지)")
            break
    if re.search(r"[₀-₉Σ∑∂∇√]", svg):
        errs.append(f"{fid}.svg: 유니코드 수학 기호·아래첨자 대신 ASCII 또는 tspan 표기")


def check_chapter(key: str) -> list[str]:
    errs: list[str] = []
    src = S.CHAPTERS / f"{key}.md"
    if not src.exists():
        return [f"{key}: 원고 없음"]
    meta, text = S.read_source(src)
    for f in ("title", "part", "dl4aice"):
        if not meta.get(f):
            errs.append(f"{key}: 머리말에 {f} 없음")
    if not (2 <= len(meta.get("objectives", [])) <= 4):
        errs.append(f"{key}: objectives는 2~4개")
    for h in REQUIRED_H2:
        if not re.search(rf"^## .*{h}", text, re.M):
            errs.append(f"{key}: '## {h}' 절 없음")
    figs = S.DIAGRAM_RE.findall(text)
    if len(figs) < 4:
        errs.append(f"{key}: 도해 {len(figs)}개 (4개 이상)")
    for fid, _ in figs:
        if not fid.startswith(key + "_"):
            errs.append(f"{key}: 도해 id {fid} 는 {key}_ 로 시작해야 함")
        check_svg(fid, errs)
    for extra in S.DIAGRAMS.glob(f"{key}_*.svg"):
        if extra.stem not in {f for f, _ in figs}:
            errs.append(f"{extra.name}: 본문에서 쓰지 않는 도해")
    opens = [m.group(1) for line in S.FENCE_RE.sub("", text).split("\n") if (m := S.CALLOUT_OPEN_RE.match(line))]
    closes = sum(1 for line in S.FENCE_RE.sub("", text).split("\n") if line.strip() == ":::")
    for o in opens:
        if o not in S.CALLOUTS:
            errs.append(f"{key}: 알 수 없는 상자 종류 :::{o}")
    if len(opens) != closes:
        errs.append(f"{key}: 상자 열림 {len(opens)} / 닫힘 {closes} 불일치")
    for kind, n in MIN_CALLOUT.items():
        if opens.count(kind) < n:
            errs.append(f"{key}: :::{kind} 상자 {opens.count(kind)}개 ({n}개 이상)")
    if "$$" not in text:
        errs.append(f"{key}: 블록 수식이 하나도 없음")
    if not S.PY_BLOCK_RE.search(text):
        errs.append(f"{key}: python 코드 블록 없음")
    if not re.search(r"<!-- verified: .+ -->", text):
        errs.append(f"{key}: 코드 검증 주석(<!-- verified: ... -->) 없음")
    log = S.WS / "qa" / "code" / f"{key}.txt"
    if not log.exists() or "모두 통과" not in log.read_text(encoding="utf-8").split("\n")[0]:
        errs.append(f"{key}: scripts/run_code.py {key} 통과 기록 없음")
    words = len(re.findall(r"\S+", S.FENCE_RE.sub("", text)))
    if not (1800 <= words <= 5200):
        errs.append(f"{key}: 본문 {words}어절 (1,800~5,200)")
    check_text(key, text, errs)
    errs += check_quiz(key, chapter=True)
    return errs


def check_quiz(key: str, chapter: bool) -> list[str]:
    errs: list[str] = []
    src = S.QUIZZES / f"{key}.md"
    if not src.exists():
        return [f"{key}: 문제 원고 없음"]
    text = S.read_source(src)[1]
    _, items = S.parse_quiz(text)
    for it in items:
        errs += [f"{key} {it['id']}: {e}" for e in it["errors"]]
        if len(it["explain"]) < 40:
            errs.append(f"{key} {it['id']}: 해설이 너무 짧음")
    ids = [it["id"] for it in items]
    if ids != [f"Q{i}" for i in range(1, len(ids) + 1)]:
        errs.append(f"{key}: 문항 번호가 Q1부터 순서대로가 아님 {ids}")
    types = [it["type"] for it in items]
    if chapter:
        if not (6 <= len(items) <= 8):
            errs.append(f"{key}: 문항 {len(items)}개 (6~8개)")
        if types.count("계산") < 2 or types.count("객관식") < 2 or types.count("서술") < 1:
            errs.append(f"{key}: 유형 구성 부족 (객관식 2+, 계산 2+, 서술 1+) {types}")
    answers = [it["answer"] for it in items if it["type"] == "객관식"]
    if len(answers) >= 4 and max(answers.count(a) for a in set(answers)) > len(answers) * 0.5:
        errs.append(f"{key}: 객관식 정답 번호가 한쪽에 몰림 {answers}")
    check_text(f"{key} 문제", text, errs)
    return errs


VIDEO_RE = re.compile(r"youtube\.com/watch\?v=([\w-]{11})")


def check_slides(n: int) -> list[str]:
    """발표 슬라이드 원고의 형식 검사."""
    errs: list[str] = []
    key = f"week{n:02d}"
    src = S.SLIDES / f"{key}.md"
    if not src.exists():
        return [f"slides/{key}: 슬라이드 원고 없음"]
    meta, text = S.read_source(src)
    if not meta.get("title", "").startswith(f"{n}주차"):
        errs.append(f"slides/{key}: 머리말 title 은 '{n}주차 …' 로 시작")
    slides = S.split_slides(text)
    if not (14 <= len(slides) <= 30):
        errs.append(f"slides/{key}: {len(slides)}장 (14~30장)")
    for i, sl in enumerate(slides, start=1):
        if not re.match(r"#{1,2} \S", sl):
            errs.append(f"slides/{key} {i}쪽: 첫 줄은 '# 구간 제목' 또는 '## 장 제목'")
        plain = S.FENCE_RE.sub("", sl)
        lines = [ln for ln in plain.split("\n") if ln.strip() and not ln.startswith(("#", ":::", "<!--", "|---"))]
        if len(lines) > 13:
            errs.append(f"slides/{key} {i}쪽: 글이 {len(lines)}줄 (13줄 이하로 나눈다)")
        if len(S.DIAGRAM_RE.findall(sl)) > 1:
            errs.append(f"slides/{key} {i}쪽: 그림은 한 장에 하나")
    for fid, _ in S.DIAGRAM_RE.findall(text):
        if not (S.DIAGRAMS / f"{fid}.svg").exists():
            errs.append(f"slides/{key}: 없는 도해 {fid}")
    if S.PY_BLOCK_RE.search(text) or re.search(r"^```(keras|pytorch)", text, re.M):
        errs.append(f"slides/{key}: 실행 코드 블록은 넣지 않는다(짧은 예는 ```text)")
    opens = [m.group(1) for line in S.FENCE_RE.sub("", text).split("\n") if (m := S.CALLOUT_OPEN_RE.match(line))]
    closes = sum(1 for line in S.FENCE_RE.sub("", text).split("\n") if line.strip() == ":::")
    if len(opens) != closes or any(o not in S.CALLOUTS for o in opens):
        errs.append(f"slides/{key}: 상자 열림·닫힘 또는 종류가 맞지 않음")
    if not any(sl.startswith("## 보충 자료") for sl in slides):
        errs.append(f"slides/{key}: '## 보충 자료: …' 장이 없음")
    appendix = S.PAGES / "mathvideos.md"
    listed = set(VIDEO_RE.findall(appendix.read_text(encoding="utf-8"))) if appendix.exists() else set()
    for vid in sorted(set(VIDEO_RE.findall(text)) - listed):
        errs.append(f"slides/{key}: 영상 {vid} 이 부록 D(mathvideos.md)에 없음")
    check_text(f"slides/{key}", text, errs)
    return errs


def check_site() -> list[str]:
    errs: list[str] = []
    if not S.OUT.exists():
        return ["docs/ 없음 — 먼저 빌드"]
    for page in S.OUT.glob("*.html"):
        doc = page.read_text(encoding="utf-8")
        ids = set(re.findall(r'\sid="([^"]+)"', doc))
        for href in re.findall(r'(?:href|src)="([^"]+)"', doc):
            if href.startswith(("http", "mailto:", "data:")):
                continue
            path, _, frag = href.partition("#")
            if path and not (S.OUT / path).exists():
                errs.append(f"{page.name}: 깨진 링크 {href}")
            if not path and frag and frag not in ids:
                errs.append(f"{page.name}: 없는 앵커 #{frag}")
        if "@@MATH" in doc or "@@FIG" in doc:
            errs.append(f"{page.name}: 자리표시가 남아 있음")
        if "diagram--missing" in doc:
            errs.append(f"{page.name}: 빠진 도해가 있음")
        if re.search(r"(?<![\\$])\$[^$<\n]{1,80}\$", re.sub(r"<pre.*?</pre>|<code.*?</code>|<annotation.*?</annotation>", "", doc, flags=re.S)):
            errs.append(f"{page.name}: 렌더링되지 않은 $수식$ 이 남아 있음")
    css = (S.ROOT / "assets" / "style.css").read_text(encoding="utf-8")
    for m in re.finditer(r"border-(left|top)\s*:\s*([^;]+);", css):
        w = re.search(r"(\d+)px", m.group(2))
        if w and int(w.group(1)) >= 2 and "transparent" not in m.group(2):
            errs.append(f"style.css: 한쪽 가장자리 색 띠 금지 — {m.group(0)}")
    if re.search(r"box-shadow\s*:\s*inset\s+-?\d+px\s+0\s", css):
        errs.append("style.css: inset box-shadow 색 띠 금지")
    return errs


def main() -> None:
    args = [a for a in sys.argv[1:]]
    errs: list[str] = []
    if args:
        for k in args:
            if k.startswith("slides"):
                errs += check_slides(int(k[6:]))
            else:
                errs += check_chapter(k) if k.startswith("ch") else check_quiz(k, chapter=False)
    else:
        for k in S.CHAPTER_KEYS:
            errs += check_chapter(k)
        for k, _, kind in S.EXTRAS:
            if kind == "exam":
                errs += check_quiz(k, chapter=False)
            elif not (S.PAGES / f"{k}.md").exists():
                errs.append(f"{k}: 부록 원고 없음")
            else:
                check_text(k, (S.PAGES / f"{k}.md").read_text(encoding="utf-8"), errs)
        log = S.WS / "qa" / "code" / "pytorch.txt"
        if (S.PAGES / "pytorch.md").exists() and (not log.exists() or "모두 통과" not in log.read_text(encoding="utf-8").split("\n")[0]):
            errs.append("pytorch: scripts/run_pairs.py 통과 기록 없음")
        if (S.PAGES / "pytorch.md").exists():
            ptext = (S.PAGES / "pytorch.md").read_text(encoding="utf-8")
            n_pairs = len(S.PAIR_RE.findall(ptext))
            if n_pairs != len(re.findall(r"^:::pair", ptext, re.M)) or n_pairs == 0:
                errs.append("pytorch: :::pair 묶음의 형식이 맞지 않는 곳이 있음(keras, pytorch 순서의 코드 블록 두 개와 닫는 :::)")
            if log.exists() and f"묶음 {n_pairs}개" not in log.read_text(encoding="utf-8").split("\n")[0]:
                errs.append("pytorch: 실행 기록의 묶음 수가 원고와 다름 — scripts/run_pairs.py 를 다시 실행")
        for k in S.CHAPTER_KEYS:   # 챕터 본문에는 Keras·PyTorch 코드를 싣지 않는다
            src = S.CHAPTERS / f"{k}.md"
            if src.exists() and re.search(r"^```(keras|pytorch)|^\s*import (torch|tensorflow)|^\s*from (torch|tensorflow)", src.read_text(encoding="utf-8"), re.M):
                errs.append(f"{k}: Keras·PyTorch 코드는 부록 C에만 싣는다")
        for n, title, _, _ in S.WEEKS:
            errs += check_slides(n)
            page = S.PAGES / f"week{n:02d}.md"
            if page.exists() and f'title: "{n}주차 {title}"' not in page.read_text(encoding="utf-8"):
                errs.append(f"week{n:02d}: 머리말 title 이 sitecfg.WEEKS 의 제목과 다름")
        errs += check_site()
    if errs:
        print(f"오류 {len(errs)}건")
        for e in errs:
            print(" -", e)
        sys.exit(1)
    print("검사 통과")


if __name__ == "__main__":
    main()
