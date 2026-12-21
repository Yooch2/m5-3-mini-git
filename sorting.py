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


# --- 보너스 3 — 비교용 정렬 알고리즘 --------------------------------------
# 본 프로그램(LOG --sort-by)이 쓰는 것은 위의 merge_sort 뿐이다.
# 아래 둘은 "입력 크기에 따른 실행 시간을 비교한다" 는 보너스 과제를 위해
# 함께 구현한 것이다. 측정은 tools/bench_sort.py 가 한다.

def insertion_sort(items, key):
    """삽입 정렬. 새 list 를 돌려준다.

    앞에서부터 원소를 하나씩 집어, 이미 정렬된 앞부분의 알맞은 자리에 끼워 넣는다.

    복잡도:
        평균·최악 O(n**2) — 원소마다 앞부분을 거슬러 올라가야 한다.
        최선 O(n) — 이미 정렬돼 있으면 한 번씩만 비교하고 끝난다.
    안정 정렬이다. 앞의 값이 자기보다 "클 때만" 밀어내므로(`>` 비교),
    같은 값을 만나면 그 뒤에 멈춰 원래 순서가 지켜진다.
    """
    result = list(items)
    for i in range(1, len(result)):
        current = result[i]
        current_key = key(current)
        j = i - 1
        while j >= 0 and key(result[j]) > current_key:
            result[j + 1] = result[j]
            j -= 1
        result[j + 1] = current
    return result


def quick_sort(items, key):
    """퀵 정렬. 새 list 를 돌려준다 (복사본 위에서 제자리 정렬한다).

    맨 뒤 원소를 기준(피벗)으로 잡고, 기준보다 작거나 같은 것을 앞쪽으로
    교환해 모은 다음, 기준을 그 경계에 놓는다(Lomuto 분할).
    그러면 기준은 제자리를 찾은 것이므로 양옆을 각각 다시 정렬한다.

    복잡도:
        평균 O(n log n) — 기준이 대충 가운데를 가르면 깊이가 log n 이다.
        최악 O(n**2) — 이미 정렬된 입력이면 기준(맨 뒤)이 늘 최댓값이라
        한 번에 원소 하나씩만 떨어져 나가고 깊이가 n 이 된다.
        그래서 파이썬 기본 재귀 한계(1000) 에 먼저 걸린다 —
        측정 결과(docs/bonus.md)에 그 지점을 적어 두었다.
        추가 메모리는 재귀 깊이만큼만 쓴다. 병합 정렬의 O(n) 보다 적다.

    안정 정렬이 아니다. 멀리 떨어진 두 원소를 통째로 맞바꾸기 때문에
    값이 같은 원소끼리 순서가 뒤집힐 수 있다 (아래 테스트에서 실제로 뒤집힌다).
    이것이 LOG --sort-by 에 퀵 정렬을 쓰지 않은 이유다 —
    같은 초에 찍힌 커밋들의 순서가 입력마다 달라져 버린다.
    """
    result = list(items)
    _quick_sort(result, 0, len(result) - 1, key)
    return result


def _quick_sort(items, low, high, key):
    """items[low:high+1] 구간을 제자리에서 정렬한다."""
    if low < high:
        boundary = _partition(items, low, high, key)
        _quick_sort(items, low, boundary - 1, key)
        _quick_sort(items, boundary + 1, high, key)


def _partition(items, low, high, key):
    """맨 뒤를 기준으로 구간을 가르고, 기준이 놓인 자리를 돌려준다 (Lomuto).

    기준보다 작거나 같은 원소를 만날 때마다 경계를 한 칸 늘리고
    그 자리의 원소와 맞바꾼다. 이 "맞바꿈" 이 안정성을 깨뜨리는 지점이다.
    """
    pivot_key = key(items[high])
    boundary = low - 1
    for i in range(low, high):
        if key(items[i]) <= pivot_key:
            boundary += 1
            items[boundary], items[i] = items[i], items[boundary]
    items[boundary + 1], items[high] = items[high], items[boundary + 1]
    return boundary + 1
