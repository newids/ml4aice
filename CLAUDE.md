# ml4aice

dl4aice(AICE Associate 딥러닝 실전 교본)의 선행 과정인 『AICE Associate 머신러닝 이론 교본』을 만드는 저장소다. 이론 중심(정의 → 식 → 손계산 → 코드 확인).

## 작업할 때 먼저 읽을 것

- `_workspace/01_curriculum.md` — 목차, 공통 표기, 챕터별 명세(단일 기준)
- `_workspace/02_authoring_guide.md` — 원고·수식·상자·코드·도해·문제 형식과 문체 규칙
- `_workspace/03_design_system.md` — 사이트 디자인 기준(색 토큰, 구성, 접근성 규칙)
- `PLAN.md` — 개발 계획과 작업 배분
- `.claude/skills/korean-proofreading/SKILL.md` — 한국어 교정 기준. 글을 쓰거나 고칠 때 따른다. 교정 기록은 `_workspace/qa/korean_review/`

## 구조

- 정본: `_workspace/chapters/*.md`, `_workspace/diagrams/*.svg`, `_workspace/quizzes/*.md`, `_workspace/pages/*.md`, `_workspace/slides/*.md`(주차별 발표 슬라이드), `assets/`(style.css, app.js, slides.js)
- 빌드 결과: `docs/` (GitHub Pages). 직접 고치지 않고 `python3 scripts/build.py`로 다시 만든다.
- 목차 순서와 페이지 구성, 주간 스터디의 주차 배분(`WEEKS`)은 `scripts/sitecfg.py`. 주차를 바꾸면 `_workspace/pages/weekNN.md`, `_workspace/slides/weekNN.md`, 스터디 안내, 공지문을 함께 고친다.
- 부록 C(`_workspace/pages/pytorch.md`)의 `:::pair` 묶음은 Keras 코드와 PyTorch 코드를 나란히 놓는다. 고친 뒤 `python3 scripts/run_pairs.py`로 두 코드를 실제로 실행해 확인한다(tensorflow, torch 필요: `pip install -r requirements-verify.txt`). 챕터 본문에는 Keras·PyTorch 코드를 싣지 않는다.

## 고친 뒤 실행

```bash
python3 scripts/run_code.py --all && python3 scripts/build.py && python3 scripts/check.py && node scripts/e2e.js
```

## 문구 금지 규칙 (예외 없음)

광고 문구처럼 쓰지 않는다. 대구를 맞춘 구호, 단정적인 표어, 과장된 수식어는 제목·소제목·UI 문구·본문·해설 어디에도 쓰지 않는다. 무엇을 다루는지 그대로 적는 평범한 설명문으로 쓴다. 서브에이전트에게 글 작업을 맡길 때 이 규칙을 지시문에 넣는다.

## 디자인 금지 규칙 (예외 없음)

카드·상자·버튼 등 어떤 요소에도 한쪽 가장자리(왼쪽 끝 또는 위쪽 끝)에만 다른 색을 넣는 띠 장식을 쓰지 않는다(굵게 색칠한 border-left/border-top, inset box-shadow나 ::before/::after로 만든 색 띠, 한쪽만 각진 border-radius). 구분은 전체 1px 테두리 색, 옅은 배경색, 배지·제목 색으로 한다. CSS·SVG·HTML 작업을 맡길 때 이 규칙을 지시문에 넣는다. `scripts/check.py`가 style.css를 검사한다.
