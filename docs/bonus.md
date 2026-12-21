# 보너스 과제 3가지

미션 5절의 보너스는 선택이지만 셋 다 구현했다.
아래 출력은 전부 실제로 돌려 받은 것이다.

| 미션이 요구한 것 | 구현 위치 | 확인 명령 |
|---|---|---|
| **1. Diff** — `diff <file1> <file2>` 로 두 텍스트 파일을 줄 단위 비교, 추가/삭제/공통 구분 | `text_diff.py` (`lcs_table`, `diff_lines`) · `main.py` 의 `diff` 분기 | `diff docs/samples/before.txt docs/samples/after.txt` |
| **2. Merge** — `merge <branch_name>`, 부모가 2개인 merge commit 생성 | `repository.py` 의 `merge` · `_create_commit` | `merge feature` 뒤 `log` · `path` |
| **3. 정렬 성능 비교** — 서로 다른 정렬 2개 이상 구현, 입력 크기별 실행 시간 비교 | `sorting.py` 의 `insertion_sort` · `quick_sort` (+ `merge_sort`) | `python3 tools/bench_sort.py` |

> 이 문서의 커밋 hash 는 [실행 화면](run.md) 에 적힌 세션의 것이다.
> `python3 tools/record_session.py` 로 세션을 다시 기록하면 hash 가 바뀌므로,
> 그때는 `python3 tools/check_docs.py` 로 문서가 어긋나지 않았는지 확인한다.

---

## 보너스 1 — Diff (간단 비교)

> 미션 5절 1항: "`diff <file1> <file2>` 명령을 추가해 두 텍스트 파일을 줄 단위로
> 비교한다. 추가/삭제/공통 줄을 구분해 출력한다."

### 어떻게 구현했는가

**최장 공통 부분수열(LCS)** 을 동적 계획법으로 구했다. `lcs_table` 이
"왼쪽 i 줄과 오른쪽 j 줄까지 봤을 때 공통으로 남는 최대 줄 수" 를 표로 채우고,
`diff_lines` 가 그 표를 오른쪽 아래에서 거슬러 올라가며 각 줄이
공통(` `) · 삭제(`-`) · 추가(`+`) 중 무엇인지 판정한다.

```python
if left[i - 1] == right[j - 1]:
    table[i][j] = table[i - 1][j - 1] + 1      # 두 줄이 같으면 대각선 + 1
elif table[i - 1][j] >= table[i][j - 1]:
    table[i][j] = table[i - 1][j]              # 아니면 큰 쪽을 가져온다
else:
    table[i][j] = table[i][j - 1]
```

### 실제 실행 출력

```
mini-git> diff docs/samples/before.txt docs/samples/after.txt
  def main():
      setup()
+     log()
      run()
-     done()
(1 added, 1 removed)
```

### 왜 LCS 인가 — 줄 번호로 짝지으면 어떻게 되는지

같은 자리끼리 비교하면 중간에 한 줄만 끼어들어도 그 뒤가 전부 "다른 줄" 로 밀린다.
같은 두 파일을 두 방식으로 비교해 봤다.

```
[같은 자리끼리 짝지어 비교했다면]
  def main():
      setup()
-     run()
+     log()
-     done()
+     run()
+     done()

[LCS 로 비교한 결과]
  def main():
      setup()
+     log()
      run()
      done()
```

`log()` 한 줄이 끼어든 것뿐인데 같은 자리 비교는 **다섯 줄이 바뀌었다**고 보고한다.
LCS 는 **추가 한 줄**로 짚는다. 사람이 실제로 한 일과 일치하는 쪽은 뒤엣것이다.

### 안 한 것과 그 이유

- **단어 단위·문자 단위 비교는 하지 않았다.** 미션이 "줄 단위로 비교한다" 로 못박았다.
- 시간·공간 복잡도가 **O(n×m)** 이다. 줄 수가 수만을 넘으면 표가 커지므로,
  그 규모에서는 공통 접두·접미를 먼저 잘라 내거나 Hunt-Szymanski 로 바꿔야 한다.
  미션이 말한 "두 텍스트 파일" 규모로 보고 간단한 쪽을 택했다. 한계는 docstring 에 적어 두었다.
- 파일을 못 읽으면 `Cannot read file: <path>` 로 끝낸다 (`main.py` 의 `read_lines`).
  없는 파일·디렉터리·UTF-8 이 아닌 파일이 모두 여기 걸린다.

---

## 보너스 2 — Merge (브랜치 병합) 흉내내기

> 미션 5절 2항: "`merge <branch_name>` 명령을 추가한다. 부모가 2개인 merge commit 을
> 생성한다(현재 브랜치의 HEAD 와 대상 브랜치의 HEAD 를 부모로)."

### 어떻게 구현했는가

`Repository.merge` 는 현재 브랜치의 HEAD 와 대상 브랜치의 HEAD 를 **그 순서대로**
부모로 넘겨 커밋을 만든다. 일반 커밋과 다른 점은 부모가 몇인지뿐이라서,
커밋을 만들고 역색인을 갱신하고 HEAD 브랜치를 옮기는 공통 부분은
`_create_commit` 하나로 묶고 `commit` 과 `merge` 가 함께 쓴다.

```python
return self._create_commit(f"Merge branch '{branch_name}'",
                           [current, other], timestamp)
```

### 실제 실행 출력

```
mini-git> merge feature
Merged branch feature into main.
[main d81e2fc] Merge branch 'feature'
Parents: f7427e9 73d17d5
mini-git> log
commit 829d1e5 (Alice, 2026-12-22 02:07:39)
Initial commit
commit 550d3ef (Bob, 2026-12-22 02:07:39)
Add login feature
commit c557e3b (Alice, 2026-12-22 02:07:39)
Add payment feature
commit 73d17d5 (Bob, 2026-12-22 02:07:39) [feature]
Fix login bug
commit f7427e9 (Alice, 2026-12-22 02:07:39)
Update docs
commit d81e2fc (Alice, 2026-12-22 02:07:39) [main]
Merge branch 'feature'
mini-git> path 829d1e5 d81e2fc
Path: 829d1e5 -> 550d3ef -> 73d17d5 -> d81e2fc
mini-git> path 550d3ef c557e3b
Path: 550d3ef -> 829d1e5 -> c557e3b
mini-git> ancestors d81e2fc
Ancestors of d81e2fc:
- 829d1e5: Initial commit
- 550d3ef: Add login feature
- 73d17d5: Fix login bug
- c557e3b: Add payment feature
- f7427e9: Update docs
mini-git> ancestors 829d1e5
No ancestors
```

### 이 보너스가 필수 기능 검증을 바꿔 놓았다

여기가 중요하다. **병합 커밋이 없으면 커밋 그래프는 나무(tree) 모양**이고,
나무에서는 두 점 사이의 무방향 경로가 **언제나 하나뿐**이다.
즉 미션 4절 5항의 "최단 경로가 여러 개면 사전순이 가장 작은 경로를 고른다" 는
규칙이 **한 번도 발동하지 않는다.**

병합 커밋을 만들고 나서야 갈래가 합쳐지는 지점이 생긴다. 위 출력의 그래프는 이렇다.

```
829d1e5 (Initial commit)
  ├── 550d3ef (Add login feature) ── 73d17d5 (Fix login bug) ──┐
  └── c557e3b (Add payment feature) ── f7427e9 (Update docs) ──┤
                                                          d81e2fc (Merge branch 'feature')
```

뿌리 `829d1e5` 에서 병합 커밋 `d81e2fc` 까지 가는 길은 **간선 3개짜리로 둘**이다.
구현은 `550d3ef` 쪽을 골랐다 — `"550d3ef" < "c557e3b"` 이기 때문이다.
양쪽 가지의 커밋 수를 같게 맞춘 것도 이 장면을 보이기 위해서다
(길이가 다르면 짧은 쪽 하나만 최단 경로가 되어 비교할 일이 없다).

ANCESTORS 도 마찬가지다. 병합 커밋의 조상을 따라 올라가면 두 갈래가
뿌리에서 만나므로, 그제야 "같은 조상을 두 번 담지 않는다" 는 처리가 일을 한다.
위 출력에서 조상이 5개로 나오는 것이 그 결과다 (뿌리가 한 번만 들어 있다).

### 실제 git 과 다른 점 (솔직히 적어 둔다)

- **파일 내용을 합치지 않는다.** 미션 7절이 "파일 내용 추적은 구현하지 않는다" 로
  범위를 그었다. 그래서 충돌(conflict) 이라는 개념 자체가 없다.
- **fast-forward 도, "Already up to date" 판단도 하지 않는다.** 언제나 병합 커밋을 만든다.
  대상 브랜치가 이미 조상이어도 그렇다. 그래도 DAG 는 깨지지 않지만,
  실제 git 이라면 커밋을 만들지 않았을 자리다.
- 막은 것은 둘뿐이다. 자기 자신과의 병합(`Cannot merge a branch into itself`)과,
  어느 한쪽에 커밋이 없는 경우(`Nothing to merge`).

---

## 보너스 3 — 정렬 알고리즘 성능 비교

> 미션 5절 3항: "서로 다른 정렬 알고리즘을 2개 이상 구현하고, 입력 크기에 따른
> 실행 시간을 비교한다."

### 어떻게 구현했는가

셋을 직접 구현했다. 모두 `key` 함수로 비교 기준을 바꿔 끼울 수 있다.

| 알고리즘 | 평균 | 최악 | 최선 | 안정 | 추가 메모리 |
|---|---|---|---|---|---|
| 병합 `merge_sort` | O(n log n) | O(n log n) | O(n log n) | 그렇다 | O(n) |
| 삽입 `insertion_sort` | O(n²) | O(n²) | O(n) | 그렇다 | O(1) |
| 퀵 `quick_sort` | O(n log n) | O(n²) | O(n log n) | 아니다 | O(log n) |

입력 모양을 **무작위 · 이미 정렬됨 · 역순** 세 가지로 나눈 것은,
퀵 정렬의 최악(이미 정렬된 입력)과 삽입 정렬의 최선(같은 입력)이
서로 정반대로 나타나기 때문이다. 한 가지 모양만 재면 그 대비가 보이지 않는다.

### 실제 실행 출력

```
파이썬 3.14.8 · 재귀 한계 1000

[무작위 입력] 단위: 밀리초
   크기 |         병합 |         삽입 |          퀵
--------------------------------------------
    100 |       0.05 |       0.06 |       0.03
    500 |       0.32 |       1.66 |       0.18
   1000 |       0.70 |       6.94 |       0.38
   2000 |       1.53 |      28.66 |       0.89
   4000 |       3.34 |     113.48 |       1.80

[정렬됨 입력] 단위: 밀리초
   크기 |         병합 |         삽입 |          퀵
--------------------------------------------
    100 |       0.04 |       0.00 |       0.14
    500 |       0.24 |       0.02 |       3.52
   1000 |       0.53 |       0.04 | 재귀한계 초과
   2000 |       1.12 |       0.09 | 재귀한계 초과
   4000 |       2.37 |       0.18 | 재귀한계 초과

[역순 입력] 단위: 밀리초
   크기 |         병합 |         삽입 |          퀵
--------------------------------------------
    100 |       0.04 |       0.12 |       0.12
    500 |       0.26 |       3.21 |       2.97
   1000 |       0.54 |      13.50 | 재귀한계 초과
   2000 |       1.14 |      55.77 | 재귀한계 초과
   4000 |       2.45 |     225.62 | 재귀한계 초과
```

### 수치가 말해 주는 것

- **무작위 입력** — 삽입 정렬은 크기가 500 → 4000(8배)일 때 1.66 → 113.48ms,
  약 68배가 됐다. 8² = 64 에 가깝다. O(n²) 가 그대로 보인다.
  병합·퀵은 0.32 → 3.34, 0.18 → 1.80ms 로 10배 남짓이다.
- **이미 정렬된 입력** — 뒤집힌다. 삽입 정렬은 비교를 한 번씩만 하고 끝나
  4000개를 0.18ms 에 정렬한다(최선 O(n), 세 알고리즘 중 가장 빠르다).
  퀵 정렬은 기준(맨 뒤 원소)이 늘 최댓값이라 한 번에 원소 하나씩만 떨어져 나가고,
  재귀 깊이가 n 까지 늘어 **크기 1000 부터 파이썬 재귀 한계(1000)에 먼저 걸린다.**
- **병합 정렬만 세 입력에서 값이 거의 같다** (4000개에 3.34 / 2.37 / 2.45ms).
  최악과 평균이 같다는 뜻이고, 그래서 본 프로그램의 `LOG --sort-by` 에 쓸 것으로 골랐다.

### 재귀 한계는 버그가 아니라 측정 결과다

퀵 정렬이 멈추는 것을 피하려고 기준을 가운데나 무작위로 바꿀 수도 있었다.
그러면 최악이 거의 나타나지 않아 **"최악 O(n²)" 를 실측으로 보일 수 없다.**
교과서대로 맨 뒤를 기준으로 두고, 멈추는 지점을 그대로 적는 쪽을 택했다.
측정 도구는 `RecursionError` 를 잡아 `재귀한계 초과` 로 표시한다.
`TestBonusSorting.test_quick_sort_hits_recursion_limit_on_sorted_input` 이
이 동작을 고정해 두었다.

### 만들다 고친 것

처음에는 퀵 정렬을 작은 것·같은 것·큰 것 세 묶음으로 나누는 방식으로 짰다.
그 구현은 각 묶음이 원래 순서를 지켜서 **결과적으로 안정 정렬**이었는데,
docstring 에는 "안정 정렬이 아니다" 라고 적어 둔 상태였다. 문서가 거짓이 된 셈이다.
교과서대로 제자리 분할(Lomuto)로 바꾸고 나서야 설명과 코드가 맞아떨어졌고,
같은 값이 실제로 뒤집히는 입력을 테스트에 박아 두었다.

자세한 근거는 [검증 기록](verification.md#4-정렬-알고리즘--평균최악-복잡도와-안정-정렬-여부)에 있다.
