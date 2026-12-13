"""사이트 구성(목차 순서)과 원고 파싱 공통 함수. build.py, check.py, run_code.py가 함께 쓴다."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WS = ROOT / "_workspace"
CHAPTERS = WS / "chapters"
DIAGRAMS = WS / "diagrams"
QUIZZES = WS / "quizzes"
PAGES = WS / "pages"
SLIDES = WS / "slides"
OUT = ROOT / "docs"

BOOK_TITLE = "AICE Associate 머신러닝 이론 교본"
BOOK_SUB = "딥러닝 과정(dl4aice)을 시작하기 전에 읽는 선행 과정"
DL4AICE_URL = "https://newids.github.io/dl4aice/"

PARTS = [
    ("Part I. 준비", ["ch01", "ch02"]),
    ("Part II. 데이터", ["ch03", "ch04"]),
    ("Part III. 모델과 학습", ["ch05", "ch06", "ch07", "ch08"]),
    ("Part IV. 일반화와 평가", ["ch09", "ch10"]),
    ("Part V. 딥러닝으로 넘어가기", ["ch11"]),
    ("Part VI. 딥러닝 이론", ["ch12", "ch13", "ch14"]),
]
CHAPTER_KEYS = [k for _, ks in PARTS for k in ks]
# (key, 목차 표시 이름, 종류) — exam은 _workspace/quizzes/, page는 _workspace/pages/ 에 원고가 있다
# 주간 스터디: (주차, 제목, 읽을 챕터, 함께 푸는 종합 점검). 주차별 진행 자료는 _workspace/pages/weekNN.md
WEEKS = [
    (1, "머신러닝의 문제 설정", ["ch01"], None),
    (2, "이 교재에 필요한 수학", ["ch02"], None),
    (3, "데이터를 요약하고 변환하기", ["ch03", "ch04"], None),
    (4, "선형회귀와 경사하강법", ["ch05", "ch06"], None),
    (5, "로지스틱 회귀와 교차 엔트로피", ["ch07"], None),
    (6, "결정 트리와 앙상블", ["ch08"], None),
    (7, "과적합과 평가지표", ["ch09", "ch10"], None),
    (8, "신경망으로 넘어가기와 중간 점검", ["ch11"], "exam01"),
    (9, "층이 여럿인 신경망의 역전파", ["ch12"], None),
    (10, "최적화와 과적합 대응", ["ch13", "ch14"], None),
    (11, "종합 점검과 dl4aice 준비", [], "exam02"),
]
STUDY = [("study", "주간 스터디 안내", "page")] + [(f"week{n:02d}", f"{n}주차 {t}", "page") for n, t, _, _ in WEEKS]
EXTRAS = STUDY + [
    ("bridge", "dl4aice와 이어서 공부하기", "page"),
    ("exam01", "종합 이론 점검 1회", "exam"),
    ("exam02", "종합 이론 점검 2회", "exam"),
    ("exam03", "딥러닝 이론 점검", "exam"),
    ("formulas", "부록 A. 수식과 기호 정리", "page"),
    ("glossary", "부록 B. 용어집", "page"),
    ("pytorch", "부록 C. Keras 코드와 PyTorch 코드 대응", "page"),
    ("mathvideos", "부록 D. 기초 수학 개념별 추천 영상과 짧은 설명", "page"),
]

CALLOUTS = {
    "def": "정의",
    "key": "핵심 식",
    "ex": "손으로 계산하기",
    "warn": "흔한 오해",
    "link": "딥러닝 과정과의 연결",
    "note": "더 알아보기",
}
QUIZ_TYPES = {"객관식": "mc", "계산": "num", "서술": "open"}

SLIDE_SPLIT_RE = re.compile(r"^---[ \t]*$", re.M)


def split_slides(text: str) -> list[str]:
    """슬라이드 원고를 `---` 한 줄을 기준으로 장 단위로 나눈다(코드 블록 안의 --- 는 나누지 않는다)."""
    parts, buf = [], []
    for i, chunk in enumerate(FENCE_RE.split(text)):
        if i % 2:
            buf.append(chunk)
            continue
        pieces = SLIDE_SPLIT_RE.split(chunk)
        buf.append(pieces[0])
        for piece in pieces[1:]:
            parts.append("".join(buf))
            buf = [piece]
    parts.append("".join(buf))
    return [x.strip() for x in parts if x.strip()]


FENCE_RE = re.compile(r"(^```.*?^```[ \t]*$)", re.S | re.M)
DIAGRAM_RE = re.compile(r"<!--\s*DIAGRAM:\s*([\w-]+)\s*\|\s*(.+?)\s*-->")
CALLOUT_OPEN_RE = re.compile(r"^:::(\w+)[ \t]*(.*)$")
PAIR_RE = re.compile(r"^:::pair[ \t]*([^\n]*)\n```keras[ \t]*\n(.*?)^```[ \t]*\n+```pytorch[ \t]*\n(.*?)^```[ \t]*\n(.*?)^:::[ \t]*$", re.S | re.M)
PY_BLOCK_RE = re.compile(r"^```python[ \t]*\n(.*?)^```[ \t]*$", re.S | re.M)


def read_source(path: Path) -> tuple[dict, str]:
    """머리말(--- ... ---)과 본문을 나눈다. 머리말은 `key: 값`과 `  - 항목` 목록만 지원한다."""
    text = path.read_text(encoding="utf-8")
    meta: dict = {}
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return meta, text
    key = None
    for line in m.group(1).splitlines():
        if re.match(r"^\s+-\s+", line) and key:
            meta.setdefault(key, [])
            if isinstance(meta[key], list):
                meta[key].append(re.sub(r"^\s+-\s+", "", line).strip().strip('"'))
        elif ":" in line:
            key, val = line.split(":", 1)
            key = key.strip()
            val = val.strip().strip('"')
            meta[key] = val if val else []
    return meta, text[m.end():]


def parse_quiz(text: str) -> tuple[str, list[dict]]:
    """퀴즈 원고를 (머리 안내문, 문항 목록)으로 나눈다."""
    parts = re.split(r"^### +(Q\d+)\s*\[(.+?)\]\s*(.*)$", text, flags=re.M)
    intro = parts[0].strip()
    items = []
    for i in range(1, len(parts), 4):
        qid, qtype, title, block = parts[i], parts[i + 1].strip(), parts[i + 2].strip(), parts[i + 3]
        item = {"id": qid, "type": qtype, "title": title, "errors": []}
        m = re.search(r"^\*\*정답:\*\*[ \t]*(.*?)(?=^\*\*(?:허용오차|해설):\*\*)", block, re.S | re.M)
        e = re.search(r"^\*\*해설:\*\*[ \t]*(.*)\Z", block, re.S | re.M)
        t = re.search(r"^\*\*허용오차:\*\*[ \t]*(\S+)", block, re.M)
        if not m:
            item["errors"].append("**정답:** 줄(또는 뒤따르는 **해설:**)이 없음")
        if not e:
            item["errors"].append("**해설:** 줄이 없음")
        body = block[: m.start()] if m else block
        item["answer"] = m.group(1).strip() if m else ""
        item["explain"] = re.sub(r"\n---\s*\Z", "", e.group(1).strip()).strip() if e else ""
        item["tol"] = t.group(1) if t else "0.01"
        body = re.sub(r"\n---\s*\Z", "", body.strip()).strip()
        item["options"] = []
        if qtype == "객관식":
            lines = body.splitlines()
            j = len(lines)
            opts = []
            while j > 0 and (re.match(r"^\d+\.\s+", lines[j - 1]) or not lines[j - 1].strip()):
                j -= 1
                if lines[j].strip():
                    opts.insert(0, re.sub(r"^\d+\.\s+", "", lines[j]).strip())
            item["options"] = opts
            body = "\n".join(lines[:j]).strip()
            if len(opts) < 4:
                item["errors"].append("객관식 보기가 4개 미만(보기 목록은 정답 줄 바로 앞에 번호 목록으로)")
            if not re.fullmatch(r"\d+", item["answer"]) or not (1 <= int(item["answer"]) <= max(len(opts), 1)):
                item["errors"].append(f"객관식 정답은 보기 번호 하나여야 함: {item['answer']!r}")
        elif qtype == "계산":
            try:
                float(item["answer"])
                float(item["tol"])
            except ValueError:
                item["errors"].append(f"계산 문항의 정답·허용오차는 숫자만: {item['answer']!r}")
        elif qtype != "서술":
            item["errors"].append(f"알 수 없는 문항 유형 [{qtype}]")
        item["body"] = body
        items.append(item)
    return intro, items
