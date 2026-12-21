"""커밋 그래프 탐색 — 위상 정렬, 최단 경로, 조상.

그래프 전용 라이브러리를 쓰지 않고 list · dict · set 만으로 구현한다.
큐가 필요한 자리에서는 list 에 읽기 위치(head) 하나를 붙여 쓴다.
list.pop(0) 은 뒤의 원소를 전부 당기느라 O(n) 이지만,
읽기 위치만 1 올리면 O(1) 이다.
"""


class CycleError(Exception):
    """위상 정렬 도중 순환을 만났을 때. DAG 가 아니라는 뜻이다."""


def topological_order(graph):
    """부모가 언제나 자식보다 앞에 오도록 커밋을 늘어놓는다 (Kahn 알고리즘).

    "최신순" 이 아니라 "부모 먼저" 가 미션 4절 5항의 LOG 요구다.
    최신순은 시간만 보면 되지만, 부모 먼저는 그래프의 선후 관계를 봐야 한다.

    방법:
        1. 커밋마다 남은 부모 수(진입 차수)를 센다.
        2. 부모가 없는 커밋을 큐에 넣는다.
        3. 큐에서 하나 꺼내 출력하고, 그 자식들의 남은 부모 수를 1 줄인다.
           0 이 된 자식을 큐에 넣는다.
        4. 큐가 빌 때까지 되풀이한다.

    꺼낸 커밋 수가 전체보다 적으면 어딘가에 순환이 있다는 뜻이므로
    CycleError 를 낸다 — 이 검사가 곧 DAG 인지 확인하는 수단이다.

    시간 복잡도는 커밋 수 V 와 간선 수 E 에 대해 O(V + E).

    동률(부모 수가 동시에 0 이 된 커밋들)은 커밋이 만들어진 순서대로 나온다.
    커밋 사전과 자식 목록이 모두 생성 순서로 쌓이기 때문이다.
    """
    remaining = {}
    for commit in graph.all_commits():
        remaining[commit.hash] = len(commit.parents)

    queue = [h for h, count in remaining.items() if count == 0]
    head = 0
    ordered = []

    while head < len(queue):
        current = queue[head]
        head += 1
        ordered.append(graph.get(current))
        for child in graph.children[current]:
            remaining[child] -= 1
            if remaining[child] == 0:
                queue.append(child)

    if len(ordered) != len(graph):
        raise CycleError("commit graph is not a DAG")
    return ordered
