# 실행 화면

`python3 main.py` 를 띄워 명령을 차례로 친 기록이다.
`tools/record_session.py` 가 실제 세션에서 받아 적었다 —
손으로 고쳐 쓴 줄은 없다.

```
mini-git> init "Alice"
Initialized repository.
Current branch: main
Current user: Alice
mini-git> commit "Initial commit"
[main f317295] Initial commit
mini-git> branch feature
Created branch: feature
mini-git> switch feature
Switched to branch: feature
mini-git> commit "Add login feature"
[feature dc0440f] Add login feature
mini-git> switch main
Switched to branch: main
mini-git> commit "Add payment feature"
[main 6ea65ad] Add payment feature
mini-git> config Bob
Current user: Bob
mini-git> commit "Fix login bug"
[main f7e0b64] Fix login bug
mini-git> log
commit f317295 (Alice, 2026-12-21 21:52:09)
Initial commit
commit dc0440f (Alice, 2026-12-21 21:52:09) [feature]
Add login feature
commit 6ea65ad (Alice, 2026-12-21 21:52:09)
Add payment feature
commit f7e0b64 (Bob, 2026-12-21 21:52:09) [main]
Fix login bug
mini-git> merge feature
Merged branch feature into main.
[main 0e98911] Merge branch 'feature'
Parents: f7e0b64 dc0440f
mini-git> log
commit f317295 (Alice, 2026-12-21 21:52:09)
Initial commit
commit dc0440f (Alice, 2026-12-21 21:52:09) [feature]
Add login feature
commit 6ea65ad (Alice, 2026-12-21 21:52:09)
Add payment feature
commit f7e0b64 (Bob, 2026-12-21 21:52:09)
Fix login bug
commit 0e98911 (Bob, 2026-12-21 21:52:09) [main]
Merge branch 'feature'
mini-git> path f317295 0e98911
Path: f317295 -> dc0440f -> 0e98911
mini-git> path dc0440f 6ea65ad
Path: dc0440f -> f317295 -> 6ea65ad
mini-git> ancestors 0e98911
Ancestors of 0e98911:
- f317295: Initial commit
- dc0440f: Add login feature
- 6ea65ad: Add payment feature
- f7e0b64: Fix login bug
mini-git> ancestors f317295
No ancestors
mini-git> search "login"
Found 2 commits:

- dc0440f: Add login feature
- f7e0b64: Fix login bug
mini-git> search --author=Alice
Found 3 commits:

- f317295: Initial commit
- dc0440f: Add login feature
- 6ea65ad: Add payment feature
mini-git> search "nothing"
Found 0 commits:
mini-git> log --sort-by=date
commit f317295 (Alice, 2026-12-21 21:52:09)
Initial commit
commit dc0440f (Alice, 2026-12-21 21:52:09)
Add login feature
commit 6ea65ad (Alice, 2026-12-21 21:52:09)
Add payment feature
commit f7e0b64 (Bob, 2026-12-21 21:52:09)
Fix login bug
commit 0e98911 (Bob, 2026-12-21 21:52:09)
Merge branch 'feature'
mini-git> log --sort-by=author
commit f317295 (Alice, 2026-12-21 21:52:09)
Initial commit
commit dc0440f (Alice, 2026-12-21 21:52:09)
Add login feature
commit 6ea65ad (Alice, 2026-12-21 21:52:09)
Add payment feature
commit f7e0b64 (Bob, 2026-12-21 21:52:09)
Fix login bug
commit 0e98911 (Bob, 2026-12-21 21:52:09)
Merge branch 'feature'
mini-git> diff docs/samples/before.txt docs/samples/after.txt
  def main():
      setup()
+     log()
      run()
-     done()
(1 added, 1 removed)
mini-git> switch nope
Unknown branch: nope
mini-git> ancestors zzzzzzz
Unknown commit: zzzzzzz
mini-git> commit
Invalid args
mini-git> merge main
Cannot merge a branch into itself: main
mini-git> foo
Unknown command: foo
mini-git> exit
```
