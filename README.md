# m5-3 — mini-git

파일이 언제 어떻게 바뀌었는지 기록하는 작은 프로그램.
**커밋 그래프(DAG) · 역색인 · 정렬 알고리즘을 직접 구현**하고, 그 위에 명령어와
명령행 인터페이스를 얹었다. 파이썬 `sorted()` · `list.sort()` 는 쓰지 않았다.

```
mini-git> init "Alice"
Initialized repository.
mini-git> commit "Initial commit"
[main a1b2c3d] Initial commit
```

## 폴더 구조

```
main.py              명령행 인터페이스 — 파싱, 실행, 출력
repository.py        저장소 상태 — 브랜치, HEAD, 현재 사용자
commit_graph.py      커밋 노드와 커밋 그래프 (해시맵 기반 저장)
traverse.py          그래프 탐색 — 위상 정렬, 최단 경로, 조상
inverted_index.py    역색인 — 키워드와 작성자
sorting.py           정렬 알고리즘 직접 구현
tests/               테스트
tools/               검증·측정 스크립트
docs/                검증 기록과 보너스 설명
bonus/               보너스 과제 구현
```

## 빠른 시작

```
$ python3 main.py
```

- **필요한 것**: Python 3.10 이상. 설치할 외부 라이브러리는 없다.
- **끝내기**: `exit` 또는 `quit`

## 명령어

(구현하며 채운다)

## 제약 지키기

(구현하며 채운다)
