"""미션 제약을 지켰는지 기계적으로 확인한다.

    python3 tools/check_constraints.py

미션 4절 4항·7절이 금지한 것:
    - 정렬 관련 표준 API: sorted(), list.sort() 등
    - 그래프 전용 라이브러리
확인 삼아 min() · max() 도 함께 본다. 정렬 API 로 볼 여지가 있어
비교 루프로 직접 쓰기로 했기 때문이다.
표준 라이브러리 import 도 전부 뽑아 무엇을 쓰고 있는지 눈으로 보게 한다.
"""

import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

BANNED_CALLS = {"sorted", "min", "max"}
BANNED_METHODS = {"sort"}
BANNED_MODULES = {"heapq", "bisect", "networkx", "igraph", "graph_tool",
                  "collections", "functools"}


def python_files():
    """저장소 안의 모든 파이썬 파일."""
    found = []
    for path in ROOT.rglob("*.py"):
        if "__pycache__" in path.parts:
            continue
        found.append(path)
    return found


def main():
    problems = []
    imports = {}

    for path in python_files():
        relative = path.relative_to(ROOT)
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                target = node.func
                if isinstance(target, ast.Name) and target.id in BANNED_CALLS:
                    problems.append(f"{relative}:{node.lineno} {target.id}()")
                if isinstance(target, ast.Attribute) and target.attr in BANNED_METHODS:
                    problems.append(f"{relative}:{node.lineno} .{target.attr}()")
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    imports.setdefault(alias.name.split(".")[0], []).append(
                        f"{relative}:{node.lineno}")
            elif isinstance(node, ast.ImportFrom):
                name = (node.module or "").split(".")[0]
                imports.setdefault(name, []).append(f"{relative}:{node.lineno}")

    print(f"검사한 파일 {len(python_files())}개")
    print()
    print("[금지된 호출]")
    if problems:
        for item in problems:
            print("  " + item)
    else:
        print("  없음 — sorted() · .sort() · min() · max() 0건")

    print()
    print("[import 한 모듈]")
    local = {path.stem for path in python_files()}
    for name in imports:
        where = ", ".join(imports[name][:3])
        kind = "저장소 안" if name in local else "표준 라이브러리"
        if name in BANNED_MODULES:
            kind = "금지 대상"
            problems.append(f"import {name}")
        print(f"  {name:12} {kind:14} ({where})")

    print()
    if problems:
        print("확인 필요한 항목이 있다.")
        return 1
    print("제약 위반 없음.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
