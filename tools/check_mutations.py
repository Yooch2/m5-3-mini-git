"""테스트가 정말 무언가를 잡는지, 코드를 일부러 망가뜨려 확인한다.

    python3 tools/check_mutations.py

테스트가 전부 통과한다는 말만으로는 "검사하고 있다" 는 증거가 못 된다.
아무것도 검사하지 않아도 통과는 하기 때문이다.
그래서 핵심 로직을 한 군데씩 비틀어 사본을 만들고, 그 사본에서
테스트가 실패하는지를 본다. 실패하지 않으면 그 로직은 사실상
아무 검사도 받지 않고 있다는 뜻이다.

사본은 임시 폴더에 만들고 끝나면 지운다. 원본은 건드리지 않는다.
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# (설명, 파일, 바꾸기 전, 바꾼 뒤)
MUTATIONS = [
    ("병합 정렬에서 같은 값일 때 왼쪽을 먼저 집지 않게 한다 (안정성 깨기)",
     "sorting.py",
     "if key(left[i]) <= key(right[j]):",
     "if key(left[i]) < key(right[j]):"),

    ("최단 경로에서 hash 가 가장 작은 이웃 대신 가장 큰 이웃을 고른다",
     "traverse.py",
     "if best is None or neighbor < best:",
     "if best is None or neighbor > best:"),

    ("위상 정렬을 하지 않고 커밋을 만들어진 순서 그대로 내보낸다",
     "traverse.py",
     "    remaining = {}",
     "    return graph.all_commits()\n    remaining = {}"),

    ("역색인 대신 커밋 전체를 훑어 검색한다",
     "repository.py",
     "        return [self.graph.get(h) for h in self.index.find_keyword(keyword)]",
     "        from inverted_index import tokenize\n"
     "        want = tokenize(keyword)[0]\n"
     "        return [c for c in self.graph.all_commits()\n"
     "                if want in tokenize(c.message)]"),

    ("퀵 정렬의 분할에서 맞바꾸기를 빼 버린다",
     "sorting.py",
     "            items[boundary], items[i] = items[i], items[boundary]",
     "            pass"),
]


def failed_tests(folder):
    """그 폴더에서 테스트를 돌려 실패한 테스트 이름들을 돌려준다."""
    result = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests"],
        capture_output=True, text=True, cwd=folder, timeout=300)
    names = []
    for line in (result.stdout + result.stderr).splitlines():
        if line.startswith(("FAIL: ", "ERROR: ")):
            names.append(line.split(":", 1)[1].strip().split(" ")[0])
    return names


def main():
    print("핵심 로직을 한 군데씩 비틀어 테스트가 잡는지 본다.")
    print()
    survived = 0

    for description, filename, before, after in MUTATIONS:
        workspace = Path(tempfile.mkdtemp(prefix="mini-git-mutation-"))
        folder = workspace / "copy"
        shutil.copytree(ROOT, folder,
                        ignore=shutil.ignore_patterns("__pycache__", ".git"))
        target = folder / filename
        source = target.read_text(encoding="utf-8")
        if source.count(before) != 1:
            print(f"  [건너뜀] {filename} 에서 바꿀 자리를 찾지 못했다: {before!r}")
            shutil.rmtree(workspace)
            continue
        target.write_text(source.replace(before, after), encoding="utf-8")

        names = failed_tests(folder)
        shutil.rmtree(workspace)

        print(f"- {description}")
        print(f"  ({filename})")
        if names:
            print(f"  → 테스트 {len(names)}개가 잡았다: " + ", ".join(names))
        else:
            survived += 1
            print("  → 아무 테스트도 잡지 못했다. 이 로직은 검사되지 않고 있다.")
        print()

    if survived:
        print(f"잡히지 않은 변이 {survived}개. 테스트를 보태야 한다.")
        return 1
    print(f"변이 {len(MUTATIONS)}개 모두 테스트가 잡았다.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
