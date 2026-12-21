# m5-3 — mini-git

파일이 언제 어떻게 바뀌었는지 기록하는 작은 프로그램.
**커밋 그래프(DAG) · 그래프 탐색 · 역색인 · 정렬 알고리즘을 직접 구현**하고,
그 위에 명령어 열한 종과 명령행 인터페이스를 얹었다.
파이썬 `sorted()` · `list.sort()` 와 그래프 라이브러리는 쓰지 않았다.

```
mini-git> init "Alice"
Initialized repository.
Current branch: main
Current user: Alice
mini-git> commit "Initial commit"
[main 829d1e5] Initial commit
```

## 어디에 무엇이 있는지

평가나 질문에서 물어볼 만한 것과, 그 설명이 어디 적혀 있는지를 먼저 적어 둔다.

| 물어볼 만한 것 | 설명 위치 | 직접 확인하는 법 |
|---|---|---|
| 커밋 구조가 왜 DAG 인가 | [검증 기록 1절](docs/verification.md#1-커밋-구조가-왜-dag-인가) | `commit_graph.py` 의 `CommitGraph.add_commit` |
| 부모가 먼저 나오는 로그를 어떻게 만드는가 | [검증 기록 2절](docs/verification.md#2-부모가-먼저-나오는-로그--위상-정렬) | `traverse.py` 의 `topological_order` · `log` 명령 |
| 두 커밋 사이 최단 경로와 사전순 규칙 | [검증 기록 3절](docs/verification.md#3-두-커밋-사이-최단-경로와-특정-커밋의-모든-조상) | `traverse.py` 의 `shortest_path` · `path` 명령 |
| 특정 커밋의 모든 조상을 어떻게 찾는가 | [검증 기록 3절](docs/verification.md#3-두-커밋-사이-최단-경로와-특정-커밋의-모든-조상) | `traverse.py` 의 `ancestors` · `ancestors` 명령 |
| 정렬 복잡도와 안정 정렬 여부 | [검증 기록 4절](docs/verification.md#4-정렬-알고리즘--평균최악-복잡도와-안정-정렬-여부) | `python3 tools/bench_sort.py` |
| 역색인이 순회보다 빠른 이유 | [검증 기록 5절](docs/verification.md#5-역색인은-왜-순회-검색보다-빠른가) | `python3 tools/bench_index.py` |
| 커밋 hash 가 겹치지 않는다고 어떻게 보장하는가 | [검증 기록 6절](docs/verification.md#6-hash-가-세션-안에서-유일한가) | `python3 -m unittest discover -s tests` |
| 테스트가 정말 검사하고 있는가 | [검증 기록 7절](docs/verification.md#7-테스트가-정말-검사하고-있는가) | `python3 tools/check_mutations.py` |
| 금지된 API 를 정말 안 썼는가 | [검증 기록 8절](docs/verification.md#8-미션-제약을-지켰는가) | `python3 tools/check_constraints.py` |
| 보너스를 어떻게 했는가 | [보너스 과제 3가지](docs/bonus.md) | `python3 tools/bench_sort.py` · `merge` · `diff` |
| 실제로 돌아가는 모습 | [실행 화면](docs/run.md) | `python3 main.py` |

## 빠른 시작

```
$ python3 main.py
mini-git> init "Alice"
mini-git> commit "Initial commit"
mini-git> log
mini-git> exit
```

- **필요한 것**: Python 3.10 이상. 설치할 외부 라이브러리는 없다.
- **확인한 환경**: macOS (Darwin 27.2), Python 3.14.8.
  미션 요구는 3.10 이상인데 손에 3.10·3.11 이 없어 그 둘에서는 돌려 보지 못했다.
  3.10 전용 문법을 쓴 곳은 없다.
- **끝내기**: `exit` 또는 `quit`. `Ctrl-D` 와 `Ctrl-C` 도 트레이스백 없이 끝난다.

## 명령어

명령 이름은 대소문자를 가리지 않는다 (`INIT`, `init` 둘 다 된다).
문자열 인자에 공백이 있으면 큰따옴표로 감싼다 (`commit "Add login feature"`).

| 명령어 | 하는 일 |
|---|---|
| `init <user_name>` | 저장소 초기화. `main` 브랜치를 만들고 HEAD 를 거기 두고, 현재 작성자를 정한다 |
| `branch <branch_name>` | 현재 HEAD 가 가리키는 커밋을 가리키는 새 브랜치 생성 |
| `switch <branch_name>` | HEAD 를 그 브랜치로 옮김 |
| `commit <message>` | 현재 HEAD 를 부모로 새 커밋 생성 + 역색인 갱신 |
| `log` | **부모가 자식보다 먼저** 나오도록 출력 (위상 정렬) |
| `log --sort-by=date` | timestamp 오름차순 |
| `log --sort-by=author` | 작성자 이름 오름차순 |
| `path <commit1> <commit2>` | 무방향으로 본 최단 경로. 없으면 `No path` |
| `ancestors <commit_hash>` | 그 커밋의 모든 조상 |
| `search <keyword>` | 메시지에 그 낱말이 든 커밋 (역색인) |
| `search --author=<name>` | 그 사람이 쓴 커밋 (역색인) |
| `config <user_name>` | 작성자만 바꿈 — **미션에 없는 확장** (아래 설명) |
| `merge <branch_name>` | 부모가 둘인 병합 커밋 생성 — **보너스 2** |
| `diff <file1> <file2>` | 두 텍스트 파일 줄 단위 비교 — **보너스 1** |
| `exit` / `quit` | 끝내기 |

오류 메시지는 다섯 가지다.

| 메시지 | 언제 |
|---|---|
| `Invalid args` | 인자 개수가 맞지 않거나, 옵션 형식이 틀렸거나, 따옴표를 닫지 않았을 때 |
| `Unknown branch: <name>` | 없는 브랜치를 가리킬 때 |
| `Unknown commit: <hash>` | 없는 커밋을 가리킬 때 |
| `Unknown command: <cmd>` | 모르는 명령일 때 |
| `Not initialized. Run INIT <user_name> first.` | 초기화 전에 다른 명령을 쳤을 때 |

## 미션 요구사항이 어디에 있는지

| 미션 항목 | 구현 위치 |
|---|---|
| 4절 1항 — 대소문자 무시, 따옴표, 옵션 형식, 표준 오류 | `main.py` 의 `main` · `run_command` · `option_value` |
| 4절 2항 — 커밋 노드 최소 필드, 0개 이상의 부모, DAG, 해시맵, hash 유일성 | `commit_graph.py` 전체 |
| 4절 3항 — 역색인 2종, 순회하지 않는 검색 | `inverted_index.py` 전체 |
| 4절 4항 — 정렬 직접 구현, 비교 기준 교체 | `sorting.py` 의 `merge_sort` |
| 4절 5항 — 명령어별 동작 | `repository.py` (상태 변경) + `main.py` (출력) |
| 7절 — 알고리즘 로직을 독립 함수·클래스로 분리 | `commit_graph.py` · `traverse.py` · `inverted_index.py` · `sorting.py` 가 모두 출력을 하지 않는다 |
| 8절 — 결과 예시의 출력 형태 | [실행 화면](docs/run.md) 과 대조 |

호출 방향은 한쪽이다. `main.py` → `repository.py` → (`commit_graph` · `traverse` ·
`inverted_index` · `sorting`). 알고리즘 쪽 네 파일에는 `print` 가 한 줄도 없고,
저장소 쪽은 화면 형식을 모른다.

## 미션이 "자유" 로 둔 자리에서 고른 것

| 고른 것 | 왜 |
|---|---|
| hash 는 `sha1(작성자+메시지+시각+일련번호)` 의 **앞 7자리** | 같은 사람이 같은 메시지를 같은 초에 두 번 커밋해도 겹치지 않게 일련번호를 섞었다. 7자리로 자르면 드물게 부딪히므로, 이미 쓴 값이 나오면 일련번호를 올려 다시 만든다. **10만 커밋에서 실제로 13번 부딪혔다** |
| `timestamp` 는 **초 단위 정수** | 결과 예시의 표기가 초 단위다. 같은 초 커밋이 자주 생기므로 동률 처리를 보일 기회도 된다 |
| LOG 동률은 **커밋 생성 순서** | 결과 예시가 생성순이다. 출력이 결정적이라 테스트로 고정할 수 있다 |
| `--sort-by` 동률도 **생성 순서** | 안정 정렬(병합 정렬)을 쓰므로 따로 규칙을 만들지 않아도 그렇게 된다 |
| 정렬은 **병합 정렬** | 입력이 어떻게 생겼든 O(n log n) 이고 안정 정렬이다 |
| 최단 경로는 **목적지 기준 거리표 + 단계별 최소 hash** | 단순 BFS 되짚기로는 "사전순이 가장 작은 경로" 를 보장하지 못한다. hash 길이를 고정한 것이 이 비교를 단순하게 만든다 |
| ANCESTORS 에 **자기 자신은 넣지 않음** | "조상" 의 일반적인 뜻 |
| 명령 파싱은 `shlex.split` | 따옴표 처리가 요구사항이고, `shlex` 는 정렬·그래프와 무관한 표준 모듈이다. 직접 파서를 쓰면 미션 취지(자료구조·알고리즘)와 상관없는 분량만 는다 |
| 저장은 **메모리에만** | 미션 7절이 "데이터 영속성은 구현하지 않아도 된다" 고 했다 |

## 미션보다 넓히거나 다르게 한 곳

평가할 때 대조하기 쉽도록 모아 둔다.

1. **`CONFIG <user_name>` 은 미션 명령 목록에 없다.**
   미션은 `INIT` 에서만 작성자를 정하는데 `INIT` 은 저장소를 처음부터 다시 시작한다.
   그 둘만으로는 한 세션에 작성자가 둘 이상인 상황을 만들 수 없고,
   그러면 미션이 함께 요구한 **작성자 역색인 · `SEARCH --author` · `LOG --sort-by=author`**
   가 무엇을 하는지 보일 방법이 없다. 그래서 작성자만 바꾸는 명령을 따로 두었다.
2. **키워드 토큰의 양끝 구두점을 떼어 낸다.**
   미션 4절 3항의 최소 기준은 "공백으로 split + lower" 뿐이다. 그대로 두면
   `"Add login feature."` 의 마지막 토큰이 `feature.` 가 되어 `search feature` 로 찾히지 않는다.
   작성자는 반대로 **원문 그대로** 비교한다 (lower 정규화 대상은 메시지 키워드라고 적혀 있다).
3. **`log` 의 브랜치 표시가 결과 예시와 조금 다르다.**
   미션 8절 예시에는 첫 커밋 `a1b2c3` 과 마지막 커밋 `g7h8i9` **양쪽에 `[main]`** 이 붙어 있다.
   브랜치는 커밋 하나만 가리키므로, 여기서는 **실제로 가리키는 커밋에만** 붙였다.
   한 커밋을 여러 브랜치가 가리키면 `[main, feature]` 처럼 함께 적는다.
   정렬 옵션을 준 로그에는 브랜치를 붙이지 않았다 — 이건 예시를 그대로 따랐다.
4. **검색은 낱말 단위 완전 일치다.** 부분 문자열 검색은 넣지 않았다.
   그러려면 모든 낱말을 훑어야 해서 "모든 커밋을 순회하지 않는다" 는 요구와 부딪힌다.

## 제약 지키기

미션이 금지한 것은 정렬 관련 표준 API(`sorted()`, `list.sort()` 등)와
그래프 전용 라이브러리다. 확인 삼아 `min()` · `max()` · `collections` · `functools` 도
금지로 두고 기계로 검사한다.

```
$ python3 tools/check_constraints.py
...
제약 위반 없음.
```

큐가 필요한 자리(위상 정렬, BFS)에서는 `collections.deque` 대신 list 에
읽기 위치 하나를 붙여 썼다. `list.pop(0)` 이 O(n) 인 것을 피하면서
기본 자료형만 쓰기 위해서다.

## 보너스 과제 3가지

미션 5절의 보너스는 선택이지만 셋 다 구현했다. 자세한 것은
[보너스 과제 3가지](docs/bonus.md) 에 있다.

| 보너스 | 어떻게 | 확인 |
|---|---|---|
| 1. Diff | 최장 공통 부분수열(LCS) 동적 계획법 | `diff docs/samples/before.txt docs/samples/after.txt` |
| 2. Merge | 현재 HEAD 와 대상 브랜치 HEAD 를 부모로 하는 커밋 | `merge feature` 뒤 `log` · `path` |
| 3. 정렬 성능 비교 | 병합 · 삽입 · 퀵 세 가지를 입력 모양 3종 × 크기 5종으로 측정 | `python3 tools/bench_sort.py` |

보너스 2 가 필수 기능 검증을 바꿔 놓았다. **병합 커밋이 없으면 커밋 그래프는 나무 모양**이라
두 점 사이 경로가 늘 하나뿐이고, 미션이 요구한 "최단 경로가 여럿이면 사전순이 가장 작은 것"
규칙이 한 번도 발동하지 않는다. 병합 커밋을 만들고 나서야 그 장면이 생긴다.

## 테스트와 검증

```
$ python3 -m unittest discover -s tests
Ran 54 tests in 0.307s

OK
```

- `-t .` 를 주면 `tests` 가 패키지가 아니라 실패한다. 위 명령 그대로 쓰면 된다.
- 최단 경로는 **완전탐색과 대조**했다. 무작위 그래프 60개의 모든 커밋 쌍에서,
  가능한 단순 경로를 전부 뒤져 구한 최소와 구현 결과가 같은지 본다.
- 테스트가 정말 검사하는지는 **코드를 일부러 망가뜨려** 확인했다
  (`python3 tools/check_mutations.py` — 변이 5개 모두 테스트가 잡는다).
- 문서가 코드·출력과 어긋나지 않는지도 기계로 본다
  (`python3 tools/check_docs.py` — 링크 · 커밋 hash · 측정값).

## 폴더 구조

```
main.py              명령행 인터페이스 — 파싱, 실행, 출력
repository.py        저장소 상태 — 브랜치, HEAD, 현재 사용자, 명령 수행
commit_graph.py      커밋 노드와 커밋 그래프 (해시맵 + 자식 인접 리스트)
traverse.py          그래프 탐색 — 위상 정렬, 최단 경로, 조상
inverted_index.py    역색인 — 키워드와 작성자
sorting.py           정렬 직접 구현 — 병합 (+ 보너스용 삽입 · 퀵)
text_diff.py         보너스 1 — LCS 기반 줄 단위 비교
tests/               테스트 54개
tools/               검증·측정 도구 6개
docs/                실행 화면 · 검증 기록 · 보너스 설명
```
