"""보너스 1 — 두 텍스트 파일을 줄 단위로 비교한다.

최장 공통 부분수열(LCS)을 동적 계획법으로 구해, 양쪽에 공통으로 남는 줄을
가장 많이 남기는 방식으로 추가·삭제를 가른다.
줄을 하나씩 짝지어 비교하면 중간에 한 줄만 끼어들어도 그 뒤가 전부
"다른 줄" 로 밀리는데, LCS 는 그런 밀림 없이 끼어든 줄만 짚어 낸다.

시간·공간 복잡도는 두 파일의 줄 수 n, m 에 대해 O(n*m) 이다.
줄 수가 수만을 넘으면 표가 커지므로, 그 규모에서는 공통 접두·접미를 먼저
잘라 내거나 Hunt-Szymanski 같은 방법으로 바꿔야 한다. 여기서는
미션이 말한 "두 텍스트 파일 비교" 규모라 보고 간단한 쪽을 택했다.
"""

COMMON = " "
REMOVED = "-"
ADDED = "+"


def lcs_table(left, right):
    """left[:i] 와 right[:j] 의 최장 공통 부분수열 길이를 담은 표.

    table[i][j] 는 "왼쪽 i 줄과 오른쪽 j 줄까지 봤을 때 공통으로 남는 최대 줄 수".
    두 줄이 같으면 대각선 + 1, 다르면 위쪽과 왼쪽 중 큰 쪽을 가져온다.
    """
    table = [[0] * (len(right) + 1) for _ in range(len(left) + 1)]
    for i in range(1, len(left) + 1):
        for j in range(1, len(right) + 1):
            if left[i - 1] == right[j - 1]:
                table[i][j] = table[i - 1][j - 1] + 1
            elif table[i - 1][j] >= table[i][j - 1]:
                table[i][j] = table[i - 1][j]
            else:
                table[i][j] = table[i][j - 1]
    return table


def diff_lines(left, right):
    """두 줄 목록을 비교해 [(표시, 줄)] 목록을 돌려준다.

    표시는 COMMON(' ') · REMOVED('-') · ADDED('+') 셋 중 하나다.
    표를 오른쪽 아래에서 거슬러 올라가며 어느 쪽에서 왔는지를 되짚는다.

    >>> diff_lines(['a', 'b'], ['a', 'c'])
    [(' ', 'a'), ('-', 'b'), ('+', 'c')]
    """
    table = lcs_table(left, right)
    result = []
    i = len(left)
    j = len(right)
    while i > 0 or j > 0:
        if i > 0 and j > 0 and left[i - 1] == right[j - 1]:
            result.append((COMMON, left[i - 1]))
            i -= 1
            j -= 1
        elif j > 0 and (i == 0 or table[i][j - 1] >= table[i - 1][j]):
            result.append((ADDED, right[j - 1]))
            j -= 1
        else:
            result.append((REMOVED, left[i - 1]))
            i -= 1
    result.reverse()
    return result


def count_changes(diff):
    """(추가 줄 수, 삭제 줄 수)."""
    added = 0
    removed = 0
    for mark, _line in diff:
        if mark == ADDED:
            added += 1
        elif mark == REMOVED:
            removed += 1
    return added, removed
