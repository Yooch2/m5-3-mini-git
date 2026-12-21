"""커밋 노드와 커밋 그래프.

커밋 하나를 노드로, 부모 관계를 간선으로 갖는 방향성 비순환 그래프(DAG)를 만든다.
커밋은 생성된 뒤 부모가 바뀌지 않고 자기보다 먼저 만들어진 커밋만 부모로 삼으므로
순환이 생길 수 없다 — 그래서 DAG다.
"""

import hashlib

HASH_LENGTH = 7


class Commit:
    """커밋 하나. 만들어진 뒤에는 내용이 바뀌지 않는다.

    필드:
        hash      -- 세션 안에서 유일한 식별자 (16진수 HASH_LENGTH 자리)
        message   -- 커밋 메시지
        author    -- 작성자 이름
        timestamp -- 만들어진 시각 (epoch 초, 정수)
        parents   -- 부모 커밋 hash 들 (tuple). 최초 커밋은 비어 있고,
                     병합 커밋은 둘이다.
        order     -- 생성 순서 번호. 정렬·출력의 동률을 가를 때 쓴다.
    """

    def __init__(self, commit_hash, message, author, timestamp, parents, order):
        """필드를 그대로 받아 담는다. 부모는 바뀌지 않도록 tuple 로 굳힌다."""
        self.hash = commit_hash
        self.message = message
        self.author = author
        self.timestamp = timestamp
        self.parents = tuple(parents)
        self.order = order

    def __repr__(self):
        """디버깅용 표기. 화면 출력 형식은 main.py 가 따로 정한다."""
        return f"Commit({self.hash}, {self.message!r})"


def make_hash(author, message, timestamp, counter):
    """커밋 내용과 일련번호를 섞어 hash 문자열을 만든다.

    내용(작성자·메시지·시각)만으로 해시를 만들면 같은 사람이 같은 메시지를
    같은 초에 두 번 커밋했을 때 똑같은 값이 나온다. counter 를 함께 넣어 막는다.

    앞 HASH_LENGTH 자리만 쓰므로 자른 값끼리는 드물게 겹칠 수 있다.
    겹치지 않는 최종 보장은 이 함수가 아니라, 이미 쓴 hash 를 알고 있는
    CommitGraph 가 counter 를 올려 다시 부르는 쪽에서 한다.
    """
    seed = f"{author}\n{message}\n{timestamp}\n{counter}"
    return hashlib.sha1(seed.encode("utf-8")).hexdigest()[:HASH_LENGTH]


class CommitGraph:
    """커밋을 담는 그래프.

    두 가지를 함께 들고 있다.
        commits  -- hash -> Commit 사전. hash 로 찾는 일이 평균 O(1) 이다.
        children -- hash -> 그 커밋을 부모로 삼는 커밋들의 hash 목록.
                    부모 방향(parents)만으로는 자식을 찾을 때 전체를 훑어야 해서,
                    커밋을 넣을 때 역방향 간선을 함께 적어 둔다.
                    위상 정렬과 무방향 최단 경로가 이걸 그대로 쓴다.

    미션 7절이 dict · list · set 사용을 허용하므로 해시맵은 파이썬 dict 를 쓴다
    (금지된 것은 정렬 표준 API 와 그래프 전용 라이브러리다).

    순환이 생길 수 없는 이유:
        add_commit 은 이미 저장소에 있는 커밋만 부모로 받고,
        새로 만든 hash 는 그 순간 처음 등장하는 값이다.
        그래서 간선은 언제나 "나중에 생긴 커밋 -> 먼저 생긴 커밋" 한 방향뿐이고,
        되돌아오는 길이 없다.
    """

    def __init__(self):
        """빈 저장소. 커밋 사전과 자식 목록, 일련번호를 준비한다."""
        self.commits = {}
        self.children = {}
        self._counter = 0

    def __len__(self):
        """담긴 커밋 수."""
        return len(self.commits)

    def add_commit(self, message, author, timestamp, parents=()):
        """새 커밋을 만들어 저장하고 그 Commit 을 돌려준다.

        parents 에 저장소가 모르는 hash 가 있으면 KeyError 를 낸다.
        hash 는 앞 HASH_LENGTH 자리만 쓰기 때문에 아주 드물게 이미 쓴 값과
        겹칠 수 있다. 겹치면 counter 를 올려 다시 만들어 유일성을 보장한다.
        """
        for parent in parents:
            if parent not in self.commits:
                raise KeyError(parent)

        while True:
            self._counter += 1
            commit_hash = make_hash(author, message, timestamp, self._counter)
            if commit_hash not in self.commits:
                break

        commit = Commit(commit_hash, message, author, timestamp, parents,
                        order=self._counter)
        self.commits[commit_hash] = commit
        self.children[commit_hash] = []
        for parent in commit.parents:
            self.children[parent].append(commit_hash)
        return commit

    def get(self, commit_hash):
        """hash 로 커밋을 찾는다. 없으면 None."""
        return self.commits.get(commit_hash)

    def has(self, commit_hash):
        """그 hash 의 커밋이 있는지."""
        return commit_hash in self.commits

    def all_commits(self):
        """저장된 커밋 전부를 생성 순서대로 담은 list."""
        return list(self.commits.values())
