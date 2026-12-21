"""정렬 알고리즘 직접 구현.

미션 4절 4항과 7절에 따라 파이썬 표준 정렬 API(sorted(), list.sort() 등)를
쓰지 않는다. 비교 기준은 key 함수로 바꿔 끼운다.
"""


def merge_sort(items, key):
    """병합 정렬. 새 list 를 돌려준다 (원본은 건드리지 않는다).

    왜 병합 정렬인가:
        - 평균도 최악도 O(n log n) 이다. 입력이 어떻게 생겼든 성능이 같다.
        - 안정 정렬이다. 비교값이 같은 원소끼리는 원래 순서를 지킨다.
          LOG --sort-by=date 에서 같은 초에 찍힌 커밋들이 생성 순서 그대로
          나오는 것이 이 성질 덕분이다 (동률 처리 규칙을 따로 만들지 않아도 된다).
        - 대신 병합할 자리를 만드느라 O(n) 만큼 추가 메모리를 쓴다.

    key -- 원소에서 비교할 값을 꺼내는 함수. 예: lambda c: c.timestamp
    """
    if len(items) <= 1:
        return list(items)

    middle = len(items) // 2
    left = merge_sort(items[:middle], key)
    right = merge_sort(items[middle:], key)
    return _merge(left, right, key)


def _merge(left, right, key):
    """정렬된 두 목록을 순서를 지키며 하나로 합친다.

    비교값이 같을 때 왼쪽 것을 먼저 집는 것(`<=`)이 안정성의 핵심이다.
    오른쪽을 먼저 집으면 같은 값끼리 순서가 뒤집힌다.
    """
    merged = []
    i = 0
    j = 0
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    while i < len(left):
        merged.append(left[i])
        i += 1
    while j < len(right):
        merged.append(right[j])
        j += 1
    return merged
