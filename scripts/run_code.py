#!/usr/bin/env python3
"""챕터 원고의 ```python 블록을 위에서부터 한 이름공간에서 차례로 실행한다.

    python3 scripts/run_code.py ch05          # 출력은 _workspace/qa/code/ch05.txt 에도 남는다
    python3 scripts/run_code.py --all

코드 블록 바로 다음에 ```text 블록("출력:")이 있으면 실제 출력과 글자 그대로 같은지도 확인한다.
실행 대상에서 빼려면 블록 첫 줄을 `# no-run` 으로 시작한다(의사 코드 등).
"""

from __future__ import annotations

import contextlib
import difflib
import io
import re
import sys
import traceback

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import sitecfg as S  # noqa: E402


TEXT_BLOCK_RE = re.compile(r"^```text[ \t]*\n(.*?)^```[ \t]*$", re.S | re.M)


def clean(out: str) -> str:
    return "\n".join(line.rstrip() for line in out.strip("\n").split("\n"))


def run(key: str) -> bool:
    src = S.CHAPTERS / f"{key}.md"
    body = src.read_text(encoding="utf-8")
    matches = list(S.PY_BLOCK_RE.finditer(body))
    ns: dict = {"__name__": "__main__"}
    log, ok = [], True
    for i, m in enumerate(matches, start=1):
        code = m.group(1)
        if code.lstrip().startswith("# no-run"):
            log.append(f"--- block {i}: 건너뜀(no-run)")
            continue
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                exec(compile(code, f"{key}:block{i}", "exec"), ns)
        except Exception:
            ok = False
            log.append(f"--- block {i}: 실패\n{buf.getvalue()}{traceback.format_exc()}")
            continue
        got = clean(buf.getvalue())
        # 코드 블록 다음(다음 코드 블록 전)에 ```text 블록이 있으면 실제 출력과 글자 그대로 같아야 한다
        until = matches[i].start() if i < len(matches) else len(body)
        shown = TEXT_BLOCK_RE.search(body, m.end(), until)
        if shown and clean(shown.group(1)) != got:
            ok = False
            diff = "\n".join(difflib.unified_diff(clean(shown.group(1)).split("\n"), got.split("\n"), "원고의 출력", "실제 출력", lineterm=""))
            log.append(f"--- block {i}: 원고에 적은 출력이 실제와 다름\n{diff}")
        else:
            log.append(f"--- block {i}: OK{'' if shown else ' (원고에 출력 블록 없음)'}\n{got}")
    out = S.WS / "qa" / "code"
    out.mkdir(parents=True, exist_ok=True)
    text = f"# {key}: 블록 {len(matches)}개, {'모두 통과' if ok else '실패 있음'}\n" + "\n".join(log) + "\n"
    (out / f"{key}.txt").write_text(text, encoding="utf-8")
    print(text)
    return ok


if __name__ == "__main__":
    keys = S.CHAPTER_KEYS if "--all" in sys.argv else sys.argv[1:]
    results = [run(k) for k in keys if (S.CHAPTERS / f"{k}.md").exists()]
    sys.exit(0 if all(results) else 1)
