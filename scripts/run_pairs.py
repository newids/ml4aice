#!/usr/bin/env python3
"""부록 C(_workspace/pages/pytorch.md)의 `:::pair` 묶음에 실린 Keras 코드와 PyTorch 코드를 실제로 실행한다.

    python3 scripts/run_pairs.py        # 결과는 _workspace/qa/code/pytorch.txt

프레임워크별로 한 이름공간에서 위에서부터 차례로 실행한다(앞 묶음의 변수를 뒤에서 쓴다).
tensorflow 와 torch 가 설치되어 있어야 한다. 교재 빌드에는 필요 없고 이 검증에만 쓴다.
"""

from __future__ import annotations

import contextlib
import io
import os
import sys
import tempfile
import traceback

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import sitecfg as S  # noqa: E402


def main() -> int:
    text = (S.PAGES / "pytorch.md").read_text(encoding="utf-8")
    pairs = S.PAIR_RE.findall(text)
    spaces = {"keras": {"__name__": "__main__"}, "pytorch": {"__name__": "__main__"}}
    log, ok = [], True
    cwd = os.getcwd()
    with tempfile.TemporaryDirectory() as tmp:
        os.chdir(tmp)                       # 모델 저장 예제가 만드는 파일은 임시 폴더에 둔다
        try:
            for i, (title, keras, torch_code, _) in enumerate(pairs, start=1):
                for fw, code in (("keras", keras), ("pytorch", torch_code)):
                    buf = io.StringIO()
                    try:
                        with contextlib.redirect_stdout(buf):
                            exec(compile(code, f"pair{i}:{fw}", "exec"), spaces[fw])
                        log.append(f"--- {i}. {title.strip()} [{fw}]: OK\n{buf.getvalue().rstrip()}")
                    except Exception:
                        ok = False
                        log.append(f"--- {i}. {title.strip()} [{fw}]: 실패\n{buf.getvalue()}{traceback.format_exc()}")
        finally:
            os.chdir(cwd)
    import tensorflow as tf
    import torch
    head = (f"# pytorch: 묶음 {len(pairs)}개, {'모두 통과' if ok else '실패 있음'} "
            f"(tensorflow {tf.__version__}, torch {torch.__version__})\n")
    out = S.WS / "qa" / "code"
    out.mkdir(parents=True, exist_ok=True)
    (out / "pytorch.txt").write_text(head + "\n".join(log) + "\n", encoding="utf-8")
    print(head + "\n".join(log))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
