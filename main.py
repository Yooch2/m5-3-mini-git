"""Mini Git 명령행 인터페이스.

    python3 main.py

명령을 읽어 들여 파싱하고, 저장소(repository.Repository)에 시키고,
결과를 화면에 찍는 일만 한다. 알고리즘은 여기 없다.
"""

import shlex
from datetime import datetime
from pathlib import Path

import text_diff
from repository import INVALID_ARGS, MiniGitError, Repository

PROMPT = "mini-git> "
INVALID = INVALID_ARGS      # 오류 문구는 repository 에 모아 두고 가져다 쓴다


def format_time(timestamp):
    """epoch 초를 2026-12-21 09:00:00 모양으로."""
    return datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d %H:%M:%S")


def branch_tag(repo, commit_hash):
    """그 커밋을 가리키는 브랜치들을 [main] 처럼. 없으면 빈 문자열.

    둘 이상이 같은 커밋을 가리키면 [main, feature] 처럼 함께 적는다.
    """
    names = [name for name, target in repo.branches.items()
             if target == commit_hash]
    if not names:
        return ""
    return " [" + ", ".join(names) + "]"


def print_log(repo, commits, with_branch):
    """커밋 목록을 로그 형식으로 찍는다.

    commit <hash> (<작성자>, <시각>) [<브랜치>]
    <메시지>

    정렬 옵션을 준 로그에는 브랜치 표시를 붙이지 않는다 (미션 8절 예시를 따랐다).
    """
    for commit in commits:
        tag = branch_tag(repo, commit.hash) if with_branch else ""
        print(f"commit {commit.hash} ({commit.author}, "
              f"{format_time(commit.timestamp)}){tag}")
        print(commit.message)


def print_found(commits):
    """검색 결과를 찍는다. 미션 8절 예시의 'Found N commit:' 형식."""
    word = "commit" if len(commits) == 1 else "commits"
    print(f"Found {len(commits)} {word}:")
    print()
    for commit in commits:
        print(f"- {commit.hash}: {commit.message}")


def read_lines(path):
    """파일을 줄 목록으로 읽는다. 못 읽으면 MiniGitError."""
    try:
        return Path(path).read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        raise MiniGitError(f"Cannot read file: {path}")


def option_value(arg, name):
    """'--sort-by=date' 에서 'date' 를 꺼낸다. 그 옵션이 아니면 None."""
    prefix = f"--{name}="
    if arg.startswith(prefix):
        return arg[len(prefix):]
    return None


def run_command(repo, command, args):
    """명령 하나를 실행하고 결과를 찍는다.

    인자 개수가 맞지 않으면 MiniGitError(INVALID) 를 낸다.
    문자열 인자에 공백을 넣고 싶으면 따옴표로 감싸야 한다 (미션 4절 1항).
    """
    if command == "init":
        if len(args) != 1:
            raise MiniGitError(INVALID)
        repo.init(args[0])
        print("Initialized repository.")
        print(f"Current branch: {repo.head}")
        print(f"Current user: {repo.author}")

    elif command == "config":
        # 미션에 없는 확장 — 작성자만 바꾼다 (README 에 이유를 적어 두었다)
        if len(args) != 1:
            raise MiniGitError(INVALID)
        repo.set_author(args[0])
        print(f"Current user: {repo.author}")

    elif command == "branch":
        if len(args) != 1:
            raise MiniGitError(INVALID)
        repo.create_branch(args[0])
        print(f"Created branch: {args[0]}")

    elif command == "switch":
        if len(args) != 1:
            raise MiniGitError(INVALID)
        repo.switch(args[0])
        print(f"Switched to branch: {args[0]}")

    elif command == "commit":
        if len(args) != 1:
            raise MiniGitError(INVALID)
        commit = repo.commit(args[0])
        print(f"[{repo.head} {commit.hash}] {commit.message}")

    elif command == "log":
        if len(args) == 0:
            print_log(repo, repo.log(), with_branch=True)
        elif len(args) == 1:
            sort_by = option_value(args[0], "sort-by")
            if sort_by is None:
                raise MiniGitError(INVALID)
            print_log(repo, repo.log(sort_by), with_branch=False)
        else:
            raise MiniGitError(INVALID)

    elif command == "path":
        if len(args) != 2:
            raise MiniGitError(INVALID)
        found = repo.path(args[0], args[1])
        if found is None:
            print("No path")
        else:
            print("Path: " + " -> ".join(found))

    elif command == "ancestors":
        if len(args) != 1:
            raise MiniGitError(INVALID)
        found = repo.ancestors(args[0])
        if not found:
            print("No ancestors")
        else:
            print(f"Ancestors of {args[0]}:")
            for commit in found:
                print(f"- {commit.hash}: {commit.message}")

    elif command == "search":
        if len(args) != 1:
            raise MiniGitError(INVALID)
        author = option_value(args[0], "author")
        if author is not None:
            print_found(repo.search_author(author))
        else:
            print_found(repo.search(args[0]))

    elif command == "merge":
        # 보너스 2 — 부모가 둘인 병합 커밋
        if len(args) != 1:
            raise MiniGitError(INVALID)
        commit = repo.merge(args[0])
        print(f"Merged branch {args[0]} into {repo.head}.")
        print(f"[{repo.head} {commit.hash}] {commit.message}")
        print("Parents: " + " ".join(commit.parents))

    elif command == "diff":
        # 보너스 1 — 두 텍스트 파일을 줄 단위로 비교
        if len(args) != 2:
            raise MiniGitError(INVALID)
        diff = text_diff.diff_lines(read_lines(args[0]), read_lines(args[1]))
        for mark, line in diff:
            print(f"{mark} {line}")
        added, removed = text_diff.count_changes(diff)
        print(f"({added} added, {removed} removed)")

    else:
        raise MiniGitError(f"Unknown command: {command}")


def main():
    """프롬프트를 띄우고 명령을 받아 되풀이한다. exit 또는 quit 으로 끝난다."""
    repo = Repository()
    while True:
        try:
            line = input(PROMPT)
        except (EOFError, KeyboardInterrupt):
            print()
            return

        try:
            parts = shlex.split(line)
        except ValueError:
            # 따옴표를 닫지 않은 입력
            print(INVALID)
            continue

        if not parts:
            continue

        command = parts[0].lower()   # 명령어는 대소문자를 가리지 않는다
        if command in ("exit", "quit"):
            return

        try:
            run_command(repo, command, parts[1:])
        except MiniGitError as error:
            print(error)


if __name__ == "__main__":
    main()
