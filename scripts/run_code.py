#!/usr/bin/env python3
"""챕터 원고의 ```python 블록을 위에서부터 한 이름공간에서 차례로 실행한다.

    python3 scripts/run_code.py ch05          # 출력은 _workspace/qa/code/ch05.txt 에도 남는다
    python3 scripts/run_code.py --all

실행 대상에서 빼려면 블록 첫 줄을 `# no-run` 으로 시작한다(의사 코드 등).
"""

from __future__ import annotations

import contextlib
import io
import sys
import traceback

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import sitecfg as S  # noqa: E402


def run(key: str) -> bool:
    src = S.CHAPTERS / f"{key}.md"
    blocks = S.PY_BLOCK_RE.findall(src.read_text(encoding="utf-8"))
    ns: dict = {"__name__": "__main__"}
    log, ok = [], True
    for i, code in enumerate(blocks, start=1):
        if code.lstrip().startswith("# no-run"):
            log.append(f"--- block {i}: 건너뜀(no-run)")
            continue
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                exec(compile(code, f"{key}:block{i}", "exec"), ns)
            log.append(f"--- block {i}: OK\n{buf.getvalue().rstrip()}")
        except Exception:
            ok = False
            log.append(f"--- block {i}: 실패\n{buf.getvalue()}{traceback.format_exc()}")
    out = S.WS / "qa" / "code"
    out.mkdir(parents=True, exist_ok=True)
    text = f"# {key}: 블록 {len(blocks)}개, {'모두 통과' if ok else '실패 있음'}\n" + "\n".join(log) + "\n"
    (out / f"{key}.txt").write_text(text, encoding="utf-8")
    print(text)
    return ok


if __name__ == "__main__":
    keys = S.CHAPTER_KEYS if "--all" in sys.argv else sys.argv[1:]
    results = [run(k) for k in keys if (S.CHAPTERS / f"{k}.md").exists()]
    sys.exit(0 if all(results) else 1)
