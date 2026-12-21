"""저장소 상태 — 브랜치, HEAD, 현재 사용자.

커밋 그래프(commit_graph)와 역색인(inverted_index)을 들고 있으면서
명령 하나가 상태를 어떻게 바꾸는지를 담당한다.
화면에 무엇을 어떻게 찍을지는 여기서 정하지 않는다 (main.py 의 몫).
"""

import time

import sorting
from commit_graph import CommitGraph
import traverse
from inverted_index import InvertedIndex


INVALID_ARGS = "Invalid args"


class MiniGitError(Exception):
    """사용자에게 그대로 보여 줄 수 있는 오류.

    메시지 문구를 한곳에 모아 두려고 예외에 담아 던진다.
    main.py 는 이 예외를 받아 메시지만 출력한다.
    """


class Repository:
    """Mini Git 저장소 하나."""

    def __init__(self):
        """아직 초기화되지 않은 저장소. INIT 을 받아야 쓸 수 있다."""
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
            raise MiniGitError(INVALID_ARGS)
        self.graph = CommitGraph()
        self.index = InvertedIndex()
        self.branches = {"main": None}
        self.head = "main"
        self.author = user_name
        self.initialized = True

    def set_author(self, user_name):
        """현재 작성자만 바꾼다 (저장소와 커밋은 그대로).

        미션 명령 목록에 없는 확장이다. 미션은 INIT 에서만 작성자를 정하는데
        INIT 은 저장소를 처음부터 다시 시작하므로, 그 둘만으로는 한 세션 안에
        작성자가 둘 이상인 상황을 만들 수 없다. 그러면 미션이 함께 요구한
        작성자 역색인 · SEARCH --author · LOG --sort-by=author 가
        무엇을 하는지 보일 방법이 없어 작성자 교체 수단을 따로 두었다.
        """
        self.require_init()
        if not user_name:
            raise MiniGitError(INVALID_ARGS)
        self.author = user_name

    def create_branch(self, name):
        """현재 HEAD 가 가리키는 커밋을 가리키는 새 브랜치를 만든다.

        커밋이 아직 없으면 그 브랜치도 아무 커밋을 가리키지 않는다
        (첫 커밋을 하면 그때 그 브랜치가 가리키게 된다).
        """
        self.require_init()
        if not name:
            raise MiniGitError(INVALID_ARGS)
        if name in self.branches:
            raise MiniGitError(f"Branch already exists: {name}")
        self.branches[name] = self.head_commit()

    def switch(self, name):
        """HEAD 를 지정한 브랜치로 옮긴다."""
        self.require_init()
        if not name:
            raise MiniGitError(INVALID_ARGS)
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
            raise MiniGitError(INVALID_ARGS)
        if timestamp is None:
            timestamp = int(time.time())

        parent = self.head_commit()
        parents = [parent] if parent is not None else []
        return self._create_commit(message, parents, timestamp)

    def _create_commit(self, message, parents, timestamp=None):
        """커밋을 만들어 저장하고, 역색인을 갱신하고, HEAD 브랜치를 옮긴다.

        commit() 과 merge() 가 공통으로 쓴다. 둘의 차이는 부모가 몇인지뿐이다.
        """
        if timestamp is None:
            timestamp = int(time.time())
        commit = self.graph.add_commit(message, self.author, timestamp, parents)
        self.index.add(commit)
        self.branches[self.head] = commit.hash
        return commit

    def merge(self, branch_name, timestamp=None):
        """보너스 2 — 대상 브랜치를 현재 브랜치로 병합한다.

        현재 브랜치의 HEAD 와 대상 브랜치의 HEAD 를 부모로 갖는,
        부모가 둘인 병합 커밋을 만든다. 그래서 커밋 그래프에 갈래가 합쳐지는
        지점이 생기고, 그제야 PATH 의 "최단 경로가 여럿일 때" 와
        ANCESTORS 의 "같은 조상을 두 갈래로 만나는 경우" 가 실제로 나타난다.

        실제 git 과 다른 점은 README 에 적어 두었다 — 파일 내용을 합치지 않고
        (미션 7절이 파일 추적을 범위 밖으로 둔다), fast-forward 나
        "already up to date" 판단도 하지 않는다. 언제나 병합 커밋을 만든다.
        """
        self.require_init()
        if not branch_name:
            raise MiniGitError(INVALID_ARGS)
        if branch_name not in self.branches:
            raise MiniGitError(f"Unknown branch: {branch_name}")
        if branch_name == self.head:
            raise MiniGitError(f"Cannot merge a branch into itself: {branch_name}")

        current = self.head_commit()
        other = self.branches[branch_name]
        if current is None or other is None:
            raise MiniGitError("Nothing to merge: a branch has no commit yet")

        return self._create_commit(f"Merge branch '{branch_name}'",
                                   [current, other], timestamp)

    def log(self, sort_by=None):
        """커밋 목록을 돌려준다.

        sort_by 가 없으면 부모가 자식보다 먼저 오는 순서(위상 정렬)다.
        sort_by 를 주면 그 기준으로 정렬한다.
            date   -- timestamp 오름차순
            author -- 작성자 이름 오름차순

        정렬에 넣는 목록은 커밋 생성 순서이고 쓰는 정렬은 안정 정렬이므로,
        비교값이 같은 커밋들(같은 초, 같은 작성자)은 생성 순서 그대로 남는다.
        이것이 미션이 "자유" 로 둔 동률 처리 규칙이다.
        """
        self.require_init()
        if sort_by is None:
            return traverse.topological_order(self.graph)
        if sort_by == "date":
            return sorting.merge_sort(self.graph.all_commits(),
                                      key=lambda c: c.timestamp)
        if sort_by == "author":
            return sorting.merge_sort(self.graph.all_commits(),
                                      key=lambda c: c.author)
        raise MiniGitError(INVALID_ARGS)

    def path(self, source, target):
        """두 커밋 사이 최단 경로의 hash 목록. 경로가 없으면 None.

        없는 커밋을 물으면 Unknown commit 으로 막는다.
        """
        self.require_init()
        for commit_hash in (source, target):
            if not self.graph.has(commit_hash):
                raise MiniGitError(f"Unknown commit: {commit_hash}")
        return traverse.shortest_path(self.graph, source, target)

    def ancestors(self, commit_hash):
        """그 커밋의 모든 조상 (오래된 것부터)."""
        self.require_init()
        if not self.graph.has(commit_hash):
            raise MiniGitError(f"Unknown commit: {commit_hash}")
        return traverse.ancestors(self.graph, commit_hash)

    def search(self, keyword):
        """메시지에 그 낱말이 든 커밋 목록 (생성 순).

        역색인에서 hash 목록을 받아 커밋으로 바꿔 줄 뿐이다.
        커밋 전체를 훑지 않는다 — 그게 역색인을 두는 이유다.
        """
        self.require_init()
        if not keyword:
            raise MiniGitError(INVALID_ARGS)
        return [self.graph.get(h) for h in self.index.find_keyword(keyword)]

    def search_author(self, name):
        """그 사람이 쓴 커밋 목록 (생성 순). 역시 역색인에서 바로 꺼낸다."""
        self.require_init()
        if not name:
            raise MiniGitError(INVALID_ARGS)
        return [self.graph.get(h) for h in self.index.find_author(name)]
