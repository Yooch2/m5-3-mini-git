"""실제 REPL 세션을 그대로 받아 적어 docs/run.md 를 만든다.

    python3 tools/record_session.py > docs/run.md

왜 이런 도구가 필요한가:
    PATH 와 ANCESTORS 는 커밋 hash 를 인자로 받는데, hash 는 실행할 때마다
    달라진다(시각이 섞여 들어간다). 그래서 명령 목록을 미리 적어 두고
    한꺼번에 흘려보내는 방식으로는 그 두 명령을 시연할 수 없다.
    여기서는 main.py 를 열어 두고, 앞선 log 출력에서 hash 를 읽어
    다음 명령을 만들어 보낸다 — 사람이 앉아서 치는 것과 같은 순서다.

문서에 붙는 출력은 전부 이 도구가 받아 온 것이다. 손으로 고쳐 쓰지 않는다.

시나리오를 짤 때 두 가지를 일부러 맞췄다.
    - 갈라진 두 가지의 커밋 수를 같게 했다. 길이가 다르면 뿌리에서 병합 커밋까지
      가는 최단 경로가 하나뿐이어서, 미션 4절 5항의 "최단 경로가 여럿이면
      사전순이 가장 작은 경로" 규칙이 발동하는 장면을 보일 수 없다.
    - 작성자를 둘로 했다. 한 명뿐이면 작성자 역색인과 LOG --sort-by=author 가
      무엇을 하는지 출력만 봐서는 알 수 없다.
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROMPT = "mini-git> "


class Session:
    """main.py 를 띄워 놓고 한 줄씩 주고받는다."""

    def __init__(self):
        # -u 를 줘야 프롬프트가 버퍼에 갇히지 않고 바로 나온다.
        self.process = subprocess.Popen(
            [sys.executable, "-u", "main.py"],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True, cwd=ROOT)
        self.transcript = []
        self._read_until_prompt()

    def _read_until_prompt(self):
        """프롬프트가 다시 나올 때까지 한 글자씩 읽는다."""
        buffer = ""
        while not buffer.endswith(PROMPT):
            char = self.process.stdout.read(1)
            if not char:
                break
            buffer += char
        return buffer[:-len(PROMPT)] if buffer.endswith(PROMPT) else buffer

    def send(self, line):
        """명령 한 줄을 보내고 그 결과를 받아 기록한다."""
        self.process.stdin.write(line + "\n")
        self.process.stdin.flush()
        output = self._read_until_prompt()
        self.transcript.append((line, output))
        return output

    def close(self):
        self.process.stdin.write("exit\n")
        self.process.stdin.flush()
        self.process.stdin.close()
        self.process.wait(timeout=10)


def log_hashes(output):
    """log 출력에서 커밋 hash 들을 순서대로 뽑는다."""
    found = []
    for line in output.splitlines():
        if line.startswith("commit "):
            found.append(line.split()[1])
    return found


def main():
    session = Session()
    steps = [
        ("저장소를 만들고 첫 커밋", [
            'init "Alice"',
            'commit "Initial commit"',
        ]),
        ("브랜치를 갈라 양쪽에서 두 번씩 커밋", [
            'branch feature',
            'switch feature',
            'config Bob',
            'commit "Add login feature"',
            'commit "Fix login bug"',
            'switch main',
            'config Alice',
            'commit "Add payment feature"',
            'commit "Update docs"',
        ]),
        ("부모가 먼저 나오는 로그", ['log']),
    ]
    for _title, commands in steps:
        for command in commands:
            session.send(command)

    first_log = session.transcript[-1][1]
    hashes = log_hashes(first_log)

    session.send("merge feature")
    merged_log = session.send("log")
    all_hashes = log_hashes(merged_log)
    root_hash = all_hashes[0]
    merge_hash = all_hashes[-1]

    session.send(f"path {root_hash} {merge_hash}")
    session.send(f"path {hashes[1]} {hashes[2]}")
    session.send(f"ancestors {merge_hash}")
    session.send(f"ancestors {root_hash}")
    session.send('search "login"')
    session.send('search --author=Alice')
    session.send('search "nothing"')
    session.send("log --sort-by=date")
    session.send("log --sort-by=author")
    session.send("diff docs/samples/before.txt docs/samples/after.txt")
    session.send("switch nope")
    session.send(f"ancestors zzzzzzz")
    session.send("commit")
    session.send("merge main")
    session.send("foo")
    session.close()

    print("# 실행 화면")
    print()
    print("`python3 main.py` 를 띄워 명령을 차례로 친 기록이다.")
    print("`tools/record_session.py` 가 실제 세션에서 받아 적었다 —")
    print("손으로 고쳐 쓴 줄은 없다.")
    print()
    print("```")
    for command, output in session.transcript:
        print(PROMPT + command)
        if output.strip():
            print(output.rstrip("\n"))
    print(PROMPT + "exit")
    print("```")


if __name__ == "__main__":
    main()
