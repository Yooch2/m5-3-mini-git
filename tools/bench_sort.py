"""보너스 3 — 정렬 알고리즘 세 가지의 입력 크기별 실행 시간 비교.

    python3 tools/bench_sort.py

같은 입력을 병합 정렬 · 삽입 정렬 · 퀵 정렬에 각각 넣어 시간을 잰다.
입력 모양을 세 가지로 나눈 것은, 퀵 정렬의 최악(이미 정렬된 입력)과
삽입 정렬의 최선(같은 입력)이 서로 반대로 나타나기 때문이다.
"""

import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sorting import insertion_sort, merge_sort, quick_sort   # noqa: E402

IDENTITY = lambda value: value          # noqa: E731
SIZES = [100, 500, 1000, 2000, 4000]
ALGORITHMS = [("병합", merge_sort), ("삽입", insertion_sort), ("퀵", quick_sort)]


def make_input(shape, size, rng):
    """측정에 쓸 입력 한 벌."""
    if shape == "무작위":
        return [rng.randint(0, size * 10) for _ in range(size)]
    if shape == "정렬됨":
        return list(range(size))
    return list(range(size, 0, -1))     # 역순


def measure(function, data, repeats=3):
    """여러 번 돌려 가장 빠른 시간(밀리초). 재귀 한계에 걸리면 None.

    가장 빠른 값을 쓰는 것은, 느린 쪽 차이가 대개 다른 프로세스나
    가비지 컬렉션 때문이라 알고리즘 자체의 비용이 아니기 때문이다.
    """
    best = None
    for _ in range(repeats):
        start = time.perf_counter()
        try:
            function(data, key=IDENTITY)
        except RecursionError:
            return None
        elapsed = (time.perf_counter() - start) * 1000
        if best is None or elapsed < best:
            best = elapsed
    return best


def main():
    rng = random.Random(42)
    print(f"파이썬 {sys.version.split()[0]} · 재귀 한계 {sys.getrecursionlimit()}")
    for shape in ("무작위", "정렬됨", "역순"):
        print()
        print(f"[{shape} 입력] 단위: 밀리초")
        header = "   크기 | " + " | ".join(f"{name:>10}" for name, _ in ALGORITHMS)
        print(header)
        print("-" * len(header))
        for size in SIZES:
            data = make_input(shape, size, rng)
            cells = []
            for _name, function in ALGORITHMS:
                elapsed = measure(function, data)
                cells.append("재귀한계 초과" if elapsed is None
                             else f"{elapsed:10.2f}")
            print(f"{size:7} | " + " | ".join(cells))


if __name__ == "__main__":
    main()
