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
        self.hash = commit_hash
        self.message = message
        self.author = author
        self.timestamp = timestamp
        self.parents = tuple(parents)
        self.order = order

    def __repr__(self):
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
