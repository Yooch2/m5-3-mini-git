"""역색인이 전체 순회보다 빠른 이유를 수치로 확인한다.

    python3 tools/bench_index.py

같은 검색을 두 가지 방법으로 해 보고 시간을 잰다.
    역색인  -- 사전에서 그 낱말 칸만 꺼낸다 (repository.search 가 쓰는 길)
    전체순회 -- 커밋을 하나씩 돌며 메시지를 쪼개 견준다 (역색인이 없을 때의 길)

보는 곳은 배수가 아니라 "커밋이 늘어날 때 시간이 어떻게 변하는가" 다.
역색인 쪽은 커밋 수와 상관없이 거의 그대로이고(평균 O(1) + 결과 개수),
순회 쪽은 커밋 수에 비례해 늘어난다(O(n)).
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from inverted_index import tokenize                 # noqa: E402
from repository import Repository                   # noqa: E402

SIZES = [10000, 50000, 100000]
NEEDLE = "needle"
REPEATS = 20


def build(size):
    """커밋 size 개짜리 저장소. 찾을 낱말은 딱 한 커밋에만 넣는다."""
    repo = Repository()
    repo.init("Alice")
    for i in range(size):
        if i == size // 2:
            repo.commit(f"commit {i} with {NEEDLE} inside", timestamp=1700000000)
        else:
            repo.commit(f"commit {i} ordinary message", timestamp=1700000000)
    return repo


def by_index(repo):
    """역색인으로 찾기."""
    return repo.search(NEEDLE)


def by_full_scan(repo):
    """역색인 없이 전체를 훑어 찾기."""
    found = []
    for commit in repo.graph.all_commits():
        if NEEDLE in tokenize(commit.message):
            found.append(commit)
    return found


def measure(function, repo):
    """여러 번 돌려 가장 빠른 시간(밀리초)."""
    best = None
    for _ in range(REPEATS):
        start = time.perf_counter()
        function(repo)
        elapsed = (time.perf_counter() - start) * 1000
        if best is None or elapsed < best:
            best = elapsed
    return best


def main():
    print(f"파이썬 {sys.version.split()[0]} · 검색어 {NEEDLE!r} · "
          f"{REPEATS}회 중 최소값")
    print()
    print("  커밋 수 | 역색인(ms) | 전체순회(ms) |   배수 | 찾은 수")
    print("-" * 60)
    for size in SIZES:
        repo = build(size)
        index_ms = measure(by_index, repo)
        scan_ms = measure(by_full_scan, repo)
        assert len(by_index(repo)) == len(by_full_scan(repo)) == 1
        print(f"{size:9} | {index_ms:10.4f} | {scan_ms:12.2f} | "
              f"{scan_ms / index_ms:6.0f} | {len(by_index(repo)):7}")
    print()
    print("역색인 칸 하나를 꺼내는 비용은 커밋 수를 10배로 늘려도 거의 같다.")
    print("순회 쪽은 커밋 수에 그대로 비례한다.")


if __name__ == "__main__":
    main()
