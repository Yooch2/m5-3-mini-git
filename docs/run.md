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
[main 829d1e5] Initial commit
mini-git> branch feature
Created branch: feature
mini-git> switch feature
Switched to branch: feature
mini-git> config Bob
Current user: Bob
mini-git> commit "Add login feature"
[feature 550d3ef] Add login feature
mini-git> commit "Fix login bug"
[feature 73d17d5] Fix login bug
mini-git> switch main
Switched to branch: main
mini-git> config Alice
Current user: Alice
mini-git> commit "Add payment feature"
[main c557e3b] Add payment feature
mini-git> commit "Update docs"
[main f7427e9] Update docs
mini-git> log
commit 829d1e5 (Alice, 2026-12-22 02:07:39)
Initial commit
commit 550d3ef (Bob, 2026-12-22 02:07:39)
Add login feature
commit c557e3b (Alice, 2026-12-22 02:07:39)
Add payment feature
commit 73d17d5 (Bob, 2026-12-22 02:07:39) [feature]
Fix login bug
commit f7427e9 (Alice, 2026-12-22 02:07:39) [main]
Update docs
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
mini-git> search "login"
Found 2 commits:

- 550d3ef: Add login feature
- 73d17d5: Fix login bug
mini-git> search --author=Alice
Found 4 commits:

- 829d1e5: Initial commit
- c557e3b: Add payment feature
- f7427e9: Update docs
- d81e2fc: Merge branch 'feature'
mini-git> search "nothing"
Found 0 commits:
mini-git> log --sort-by=date
commit 829d1e5 (Alice, 2026-12-22 02:07:39)
Initial commit
commit 550d3ef (Bob, 2026-12-22 02:07:39)
Add login feature
commit 73d17d5 (Bob, 2026-12-22 02:07:39)
Fix login bug
commit c557e3b (Alice, 2026-12-22 02:07:39)
Add payment feature
commit f7427e9 (Alice, 2026-12-22 02:07:39)
Update docs
commit d81e2fc (Alice, 2026-12-22 02:07:39)
Merge branch 'feature'
mini-git> log --sort-by=author
commit 829d1e5 (Alice, 2026-12-22 02:07:39)
Initial commit
commit c557e3b (Alice, 2026-12-22 02:07:39)
Add payment feature
commit f7427e9 (Alice, 2026-12-22 02:07:39)
Update docs
commit d81e2fc (Alice, 2026-12-22 02:07:39)
Merge branch 'feature'
commit 550d3ef (Bob, 2026-12-22 02:07:39)
Add login feature
commit 73d17d5 (Bob, 2026-12-22 02:07:39)
Fix login bug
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
