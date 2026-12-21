"""역색인(inverted index).

커밋을 찾을 때마다 전부 훑지 않으려고, 커밋을 만드는 순간에
"이 낱말이 든 커밋들" 과 "이 사람이 쓴 커밋들" 을 미리 적어 둔다.

    검색어 -> 커밋 hash 목록

찾을 때는 사전에서 그 낱말 칸만 꺼내면 되므로, 저장된 커밋이 몇 개든
꺼내는 비용은 평균 O(1) + 결과 개수에 비례할 뿐이다.
전부 훑는 방식은 커밋 수 n 에 비례해 O(n) 이 든다.
"""

import string

PUNCTUATION = string.punctuation


def tokenize(message):
    """커밋 메시지에서 키워드 토큰을 뽑는다.

    미션 4절 3항의 최소 기준은 "공백으로 split 하고 lower 로 정규화" 다.
    여기에 더해 토큰 양끝의 구두점을 떼어 낸다 —
    그렇게 하지 않으면 "Add login feature." 의 마지막 토큰이 'feature.' 가 되어
    SEARCH feature 로는 찾히지 않는다. 미션 최소 기준을 넘어선 확장이다.

    >>> tokenize('Add login feature.')
    ['add', 'login', 'feature']
    """
    tokens = []
    for raw in message.split():
        token = raw.lower().strip(PUNCTUATION)
        if token:
            tokens.append(token)
    return tokens


class InvertedIndex:
    """키워드 색인과 작성자 색인, 두 가지를 함께 유지한다.

    by_keyword -- 토큰 -> 그 토큰이 메시지에 든 커밋 hash 목록
    by_author  -- 작성자 이름 -> 그 사람이 쓴 커밋 hash 목록

    두 목록 모두 커밋이 만들어진 순서대로 쌓이므로, 검색 결과도
    따로 정렬하지 않으면 생성 순서 그대로 나온다.
    """

    def __init__(self):
        """두 색인을 빈 사전으로 시작한다."""
        self.by_keyword = {}
        self.by_author = {}

    def add(self, commit):
        """커밋 하나를 두 색인에 모두 등록한다.

        한 메시지에 같은 낱말이 여러 번 나와도 hash 는 한 번만 들어간다.
        """
        seen = set()
        for token in tokenize(commit.message):
            if token in seen:
                continue
            seen.add(token)
            self.by_keyword.setdefault(token, []).append(commit.hash)
        self.by_author.setdefault(commit.author, []).append(commit.hash)

    def find_keyword(self, keyword):
        """그 낱말이 든 커밋 hash 목록. 없으면 빈 목록.

        찾을 때도 저장할 때와 같은 방식으로 정규화해야 맞는 칸을 연다.
        """
        tokens = tokenize(keyword)
        if len(tokens) != 1:
            return []
        return list(self.by_keyword.get(tokens[0], []))

    def find_author(self, name):
        """그 사람이 쓴 커밋 hash 목록. 없으면 빈 목록.

        작성자는 소문자로 바꾸지 않고 원문 그대로 비교한다 —
        미션 4절 3항이 lower 정규화를 말한 대상은 커밋 메시지 키워드다.
        """
        return list(self.by_author.get(name, []))
