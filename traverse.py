"""커밋 그래프 탐색 — 위상 정렬, 최단 경로, 조상.

그래프 전용 라이브러리를 쓰지 않고 list · dict · set 만으로 구현한다.
큐가 필요한 자리에서는 list 에 읽기 위치(head) 하나를 붙여 쓴다.
list.pop(0) 은 뒤의 원소를 전부 당기느라 O(n) 이지만,
읽기 위치만 1 올리면 O(1) 이다.
"""

import sorting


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


def neighbors(graph, commit_hash):
    """커밋-부모 연결을 무방향 간선으로 봤을 때 맞닿은 커밋들.

    부모 쪽(parents)과 자식 쪽(children)을 합친 것이다.
    PATH 는 방향을 따지지 않는 최단 경로를 요구하므로 양쪽을 다 본다.
    """
    result = list(graph.children[commit_hash])
    result.extend(graph.get(commit_hash).parents)
    return result


def distances_from(graph, origin):
    """origin 에서 무방향으로 몇 걸음 걸리는지를 커밋마다 재어 둔 사전 (BFS).

    간선 수가 적은 쪽을 먼저 보므로 처음 닿았을 때의 걸음 수가 곧 최단 거리다.
    닿지 못한 커밋은 사전에 아예 들어가지 않는다.
    시간 복잡도 O(V + E).
    """
    dist = {origin: 0}
    queue = [origin]
    head = 0
    while head < len(queue):
        current = queue[head]
        head += 1
        for neighbor in neighbors(graph, current):
            if neighbor not in dist:
                dist[neighbor] = dist[current] + 1
                queue.append(neighbor)
    return dist


def shortest_path(graph, source, target):
    """source 에서 target 까지 간선 수가 가장 적은 경로. 없으면 None.

    최단 경로가 여럿이면 미션 4절 5항대로
    "hash1->hash2->... 로 이어 붙였을 때 사전순이 가장 작은 경로" 를 고른다.

    방법:
        1. target 에서 BFS 를 돌려 모든 커밋의 "target 까지 남은 거리" 를 잰다.
        2. source 에서 출발해, 남은 거리가 정확히 1 줄어드는 이웃만 후보로 둔다.
           그 가운데 hash 가 가장 작은 것을 골라 한 걸음 옮기기를 되풀이한다.

    왜 이 방법인가:
        - 단순 BFS 로 부모를 기록하며 되짚는 방식은 최단 경로 하나를 주긴 하지만
          그게 사전순으로 가장 작은 경로라는 보장이 없다.
        - 남은 거리가 1 줄어드는 이웃은 반드시 target 까지 갈 수 있으므로
          막다른 길로 빠지지 않는다.
        - hash 는 길이가 모두 같다(commit_graph.HASH_LENGTH). 그래서 이어 붙인
          문자열의 사전순 비교가 "앞 칸부터 hash 를 차례로 비교" 하는 것과 같고,
          한 걸음씩 가장 작은 hash 를 고르는 것이 전체 최소가 된다.
          길이가 들쭉날쭉하면 구분자 '->' 가 끼어들어 이 성질이 깨진다.

    시간 복잡도 O(V + E).
    """
    dist = distances_from(graph, target)
    if source not in dist:
        return None

    path = [source]
    current = source
    while current != target:
        remaining = dist[current] - 1
        best = None
        for neighbor in neighbors(graph, current):
            if dist.get(neighbor) != remaining:
                continue
            if best is None or neighbor < best:
                best = neighbor
        current = best
        path.append(current)
    return path


def ancestors(graph, commit_hash):
    """그 커밋에서 부모를 따라 올라가 닿을 수 있는 모든 커밋 (Commit 목록).

    부모 방향으로만 간다 — PATH 와 달리 자식 쪽은 보지 않는다.
    한 번 본 커밋을 set 으로 기억하므로, 병합 커밋 때문에 여러 갈래가
    같은 조상에서 만나도 그 조상은 한 번만 담긴다.
    자기 자신은 조상이 아니므로 넣지 않는다.

    돌려주는 순서는 커밋이 만들어진 순서(오래된 조상 먼저)다.
    시간 복잡도 O(V + E).
    """
    seen = set()
    queue = [commit_hash]
    head = 0
    while head < len(queue):
        current = queue[head]
        head += 1
        for parent in graph.get(current).parents:
            if parent not in seen:
                seen.add(parent)
                queue.append(parent)
    found = [graph.get(h) for h in seen]
    return sorting.merge_sort(found, key=lambda c: c.order)
