"""문서가 코드·출력과 어긋나지 않았는지 확인한다.

    python3 tools/check_docs.py

문서를 쓰다 실제로 세 번 어긋났다.
    - 측정값을 다시 재고 본문 서술은 옛 숫자로 남겨 둔 적
    - 세션을 다시 기록해 커밋 hash 가 바뀌었는데 본문은 옛 hash 를 가리킨 적
    - 문서 사이 링크의 앵커가 제목과 맞지 않은 적
셋 다 사람 눈으로는 잘 안 보이므로 기계로 본다.

검사하는 것:
    1. 문서 사이 링크 — 가리키는 파일과 앵커가 실제로 있는가
    2. 커밋 hash — 본문이 말하는 hash 가 docs/run.md 세션에 있는가
    3. 측정값 — 본문에 적은 소수 수치가 같은 문서의 출력 블록 안에 있는가
"""

import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from sorting import merge_sort        # noqa: E402  저장소가 직접 만든 정렬을 쓴다
HASH_PATTERN = re.compile(r"\b[0-9a-f]{7}\b")
NUMBER_PATTERN = re.compile(r"\b\d+\.\d{2,4}\b")
# 측정값이 아닌 소수 — 파이썬 판 번호 등
NOT_MEASUREMENTS = {"3.10", "3.11", "3.12", "3.14"}


def documents():
    """검사할 마크다운 파일들. 키는 저장소 기준 경로."""
    found = {"README.md": (ROOT / "README.md").read_text(encoding="utf-8")}
    # 미션이 sorted() 를 금지하므로 여기서도 직접 만든 정렬을 쓴다
    for path in merge_sort(list((ROOT / "docs").glob("*.md")), key=str):
        found[f"docs/{path.name}"] = path.read_text(encoding="utf-8")
    return found


def anchor(title):
    """GitHub 식 앵커를 만든다 (소문자화, 공백은 하이픈, 구두점·기호는 사라짐)."""
    kept = []
    for char in title.strip().lower():
        if char.isalnum() or char in "-_ ":
            kept.append(char)
        elif unicodedata.category(char)[0] in "PS":
            continue
        else:
            kept.append(char)
    return "".join(kept).replace(" ", "-")


def headings(text):
    """그 문서가 가진 앵커들."""
    found = set()
    for line in text.splitlines():
        if line.startswith("#"):
            found.add(anchor(line.lstrip("#")))
    return found


def without_code_blocks(text):
    """``` 로 감싼 블록을 들어낸 본문."""
    return re.sub(r"```.*?```", "", text, flags=re.S)


def code_blocks(text):
    """``` 로 감싼 블록만 이어 붙인 것."""
    return "\n".join(re.findall(r"```.*?```", text, flags=re.S))


def main():
    docs = documents()
    anchors = {name: headings(text) for name, text in docs.items()}
    problems = []

    print("[1] 문서 사이 링크")
    checked = 0
    for name, text in docs.items():
        folder = Path(name).parent
        for _label, target in re.findall(r"\[([^\]]+)\]\(([^)]+)\)", text):
            if target.startswith(("http://", "https://")):
                continue
            checked += 1
            file_part, _, fragment = target.partition("#")
            if file_part:
                resolved = str((folder / file_part).as_posix()).replace("./", "")
            else:
                resolved = name
            if resolved not in docs:
                problems.append(f"{name}: 가리키는 파일이 없다 — {target}")
            elif fragment and fragment not in anchors[resolved]:
                problems.append(f"{name}: 앵커가 없다 — {target}")
    print(f"  링크 {checked}개 검사")

    print("[2] 커밋 hash 가 실행 화면과 같은가")
    session_hashes = set(HASH_PATTERN.findall(docs.get("docs/run.md", "")))
    for name, text in docs.items():
        if name == "docs/run.md":
            continue
        used = set(HASH_PATTERN.findall(text))
        for value in used - session_hashes:
            problems.append(f"{name}: hash {value} 가 docs/run.md 세션에 없다")
        if used:
            print(f"  {name}: hash {len(used)}개 — 전부 세션에 있음"
                  if not (used - session_hashes) else f"  {name}: 어긋남")

    print("[3] 본문 측정값이 출력 블록에 있는가")
    for name, text in docs.items():
        body = without_code_blocks(text)
        blocks = code_blocks(text)
        numbers = set(NUMBER_PATTERN.findall(body)) - NOT_MEASUREMENTS
        missing = [n for n in numbers if n not in blocks]
        print(f"  {name}: 수치 {len(numbers)}개" +
              ("" if not missing else f" — 출력에 없는 값 {missing}"))
        for value in missing:
            problems.append(f"{name}: 본문의 {value} 가 어느 출력 블록에도 없다")

    print()
    if problems:
        for item in problems:
            print("  " + item)
        print(f"\n어긋난 곳 {len(problems)}군데.")
        return 1
    print("문서와 출력이 어긋난 곳 없음.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
