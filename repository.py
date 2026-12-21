"""저장소 상태 — 브랜치, HEAD, 현재 사용자.

커밋 그래프(commit_graph)와 역색인(inverted_index)을 들고 있으면서
명령 하나가 상태를 어떻게 바꾸는지를 담당한다.
화면에 무엇을 어떻게 찍을지는 여기서 정하지 않는다 (main.py 의 몫).
"""

import time

from commit_graph import CommitGraph
import traverse
from inverted_index import InvertedIndex


class MiniGitError(Exception):
    """사용자에게 그대로 보여 줄 수 있는 오류.

    메시지 문구를 한곳에 모아 두려고 예외에 담아 던진다.
    main.py 는 이 예외를 받아 메시지만 출력한다.
    """


class Repository:
    """Mini Git 저장소 하나."""

    def __init__(self):
        self.graph = CommitGraph()
        self.index = InvertedIndex()
        self.branches = {}      # 브랜치 이름 -> 가리키는 커밋 hash (없으면 None)
        self.head = None        # 현재 브랜치 이름
        self.author = None      # 현재 사용자
        self.initialized = False

    # --- 상태 확인 ------------------------------------------------------

    def require_init(self):
        """초기화 전에 다른 명령을 쓰면 막는다."""
        if not self.initialized:
            raise MiniGitError("Not initialized. Run INIT <user_name> first.")

    def head_commit(self):
        """HEAD 가 가리키는 커밋 hash. 커밋이 하나도 없으면 None."""
        return self.branches.get(self.head)

    # --- 명령 -----------------------------------------------------------

    def init(self, user_name):
        """저장소를 초기화한다.

        main 브랜치를 만들어 HEAD 를 거기 두고, 현재 사용자를 정한다.
        이미 초기화된 뒤에 다시 부르면 커밋까지 모두 버리고 처음부터 시작한다.
        """
        if not user_name:
            raise MiniGitError("Invalid args")
        self.graph = CommitGraph()
        self.index = InvertedIndex()
        self.branches = {"main": None}
        self.head = "main"
        self.author = user_name
        self.initialized = True

    def create_branch(self, name):
        """현재 HEAD 가 가리키는 커밋을 가리키는 새 브랜치를 만든다.

        커밋이 아직 없으면 그 브랜치도 아무 커밋을 가리키지 않는다
        (첫 커밋을 하면 그때 그 브랜치가 가리키게 된다).
        """
        self.require_init()
        if not name:
            raise MiniGitError("Invalid args")
        if name in self.branches:
            raise MiniGitError(f"Branch already exists: {name}")
        self.branches[name] = self.head_commit()

    def switch(self, name):
        """HEAD 를 지정한 브랜치로 옮긴다."""
        self.require_init()
        if not name:
            raise MiniGitError("Invalid args")
        if name not in self.branches:
            raise MiniGitError(f"Unknown branch: {name}")
        self.head = name

    def commit(self, message, timestamp=None):
        """현재 HEAD 를 부모로 삼는 새 커밋을 만들고, HEAD 브랜치를 거기로 옮긴다.

        첫 커밋은 부모가 없다. 그 뒤부터는 부모가 하나씩 달려
        "자식 -> 부모" 방향의 간선이 생긴다.
        커밋을 만든 자리에서 역색인(키워드·작성자)도 함께 갱신한다 —
        나중에 한꺼번에 색인하려면 결국 전체를 훑어야 하기 때문이다.
        timestamp 를 주면 그 시각으로 만든다 (테스트용. 평소에는 현재 시각).
        """
        self.require_init()
        if not message:
            raise MiniGitError("Invalid args")
        if timestamp is None:
            timestamp = int(time.time())

        parent = self.head_commit()
        parents = [parent] if parent is not None else []
        commit = self.graph.add_commit(message, self.author, timestamp, parents)
        self.index.add(commit)
        self.branches[self.head] = commit.hash
        return commit

    def log(self):
        """부모가 자식보다 먼저 오도록 늘어놓은 커밋 목록."""
        self.require_init()
        return traverse.topological_order(self.graph)
