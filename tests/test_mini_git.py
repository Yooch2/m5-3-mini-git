"""Mini Git 단위 테스트.

실행:
    python3 -m unittest discover -s tests -t .

표준 unittest 만 쓴다. 정렬 결과를 확인할 때도 sorted() 를 쓰지 않는다 —
미션이 금지한 API 라 테스트 코드에도 남기지 않으려고, 대신
"앞뒤 원소가 비내림차순인가" 와 "원소 구성이 그대로인가" 를 직접 센다.
"""

import itertools
import random
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from commit_graph import CommitGraph, HASH_LENGTH, make_hash   # noqa: E402
from inverted_index import InvertedIndex, tokenize              # noqa: E402
from repository import MiniGitError, Repository                 # noqa: E402
from sorting import insertion_sort, merge_sort, quick_sort      # noqa: E402
import traverse                                                 # noqa: E402


def counts(items):
    """원소마다 몇 개인지 센 사전. 정렬 없이 구성이 같은지 비교하려고 쓴다."""
    result = {}
    for item in items:
        result[item] = result.get(item, 0) + 1
    return result


def random_graph(rng, size):
    """무작위 DAG 하나와 그 커밋 hash 목록."""
    graph = CommitGraph()
    hashes = []
    for i in range(size):
        if not hashes:
            parents = []
        else:
            count = rng.choice([0, 1, 1, 1, 2])
            if count > len(hashes):
                count = len(hashes)
            parents = rng.sample(hashes, count)
        hashes.append(graph.add_commit(f"c{i}", "A", 1, parents).hash)
    return graph, hashes


class TestCommitGraph(unittest.TestCase):
    def test_hash_is_fixed_length_hex(self):
        value = make_hash("Alice", "msg", 1, 1)
        self.assertEqual(len(value), HASH_LENGTH)
        self.assertTrue(all(c in "0123456789abcdef" for c in value))

    def test_same_content_same_second_still_unique(self):
        """같은 사람이 같은 메시지를 같은 초에 두 번 커밋해도 hash 가 겹치지 않는다."""
        graph = CommitGraph()
        first = graph.add_commit("same", "Alice", 1700000000)
        second = graph.add_commit("same", "Alice", 1700000000)
        self.assertNotEqual(first.hash, second.hash)

    def test_many_commits_have_unique_hashes(self):
        """hash 를 7자리로 자르면 겹칠 수 있다. 저장소가 그걸 막는지 본다.

        7자리 16진수는 16**7 = 약 2억 7천만 가지다. 10만 개를 만들면
        생일 문제로 몇 번은 반드시 부딪힌다 (실측 13번).
        커밋 수가 그대로 10만이면 부딪힐 때마다 다시 만들어 피했다는 뜻이고,
        counter 가 10만보다 커졌다는 것은 그 재생성이 실제로 일어났다는 뜻이다.
        2만 개로는 한 번도 안 부딪혀서 이 검사가 아무것도 잡지 못했다.
        """
        graph = CommitGraph()
        total = 100000
        for i in range(total):
            graph.add_commit(f"commit {i}", "Alice", 1700000000)
        self.assertEqual(len(graph.commits), total)
        self.assertGreater(graph._counter, total,
                           "해시 충돌이 한 번도 없어 재생성 경로를 검사하지 못했다")

    def test_unknown_parent_rejected(self):
        graph = CommitGraph()
        with self.assertRaises(KeyError):
            graph.add_commit("bad", "Alice", 1, ["zzzzzzz"])

    def test_children_link_is_recorded(self):
        graph = CommitGraph()
        root = graph.add_commit("root", "Alice", 1)
        left = graph.add_commit("left", "Alice", 1, [root.hash])
        right = graph.add_commit("right", "Alice", 1, [root.hash])
        self.assertEqual(graph.children[root.hash], [left.hash, right.hash])
        self.assertEqual(graph.children[left.hash], [])

    def test_all_commits_follows_creation_order(self):
        graph = CommitGraph()
        made = [graph.add_commit(f"c{i}", "Alice", 1).hash for i in range(5)]
        self.assertEqual([c.hash for c in graph.all_commits()], made)


class TestTopologicalOrder(unittest.TestCase):
    def test_parent_always_comes_before_child(self):
        rng = random.Random(1)
        for _ in range(200):
            graph, _hashes = random_graph(rng, rng.randint(1, 12))
            ordered = traverse.topological_order(graph)
            position = {c.hash: i for i, c in enumerate(ordered)}
            self.assertEqual(len(ordered), len(graph))
            for commit in ordered:
                for parent in commit.parents:
                    self.assertLess(position[parent], position[commit.hash])

    def test_empty_graph(self):
        self.assertEqual(traverse.topological_order(CommitGraph()), [])

    def test_cycle_is_detected(self):
        """CommitGraph 로는 순환을 만들 수 없으므로 자료구조를 직접 비틀어 확인한다."""
        graph = CommitGraph()
        first = graph.add_commit("a", "Alice", 1)
        second = graph.add_commit("b", "Alice", 1, [first.hash])
        first.parents = (second.hash,)
        graph.children[second.hash].append(first.hash)
        with self.assertRaises(traverse.CycleError):
            traverse.topological_order(graph)

    def test_mission_example_order(self):
        """미션 8절 예시와 같은 모양에서 예시와 같은 순서가 나오는지."""
        repo = Repository()
        repo.init("Alice")
        repo.commit("Initial commit")
        repo.create_branch("feature")
        repo.switch("feature")
        repo.commit("Add login feature")
        repo.switch("main")
        repo.commit("Add payment feature")
        self.assertEqual([c.message for c in repo.log()],
                         ["Initial commit", "Add login feature",
                          "Add payment feature"])


class TestShortestPath(unittest.TestCase):
    def brute_force(self, graph, source, target):
        """모든 단순 경로를 뒤져 (간선 수, 경로 문자열) 최소를 구한다."""
        best = None
        stack = [(source, [source], {source})]
        while stack:
            current, path, seen = stack.pop()
            if current == target:
                candidate = (len(path), "->".join(path))
                if best is None or candidate < best:
                    best = candidate
                continue
            for neighbor in traverse.neighbors(graph, current):
                if neighbor not in seen:
                    stack.append((neighbor, path + [neighbor], seen | {neighbor}))
        return best

    def test_matches_brute_force_on_random_graphs(self):
        """최단 길이와 사전순 최소를 완전탐색 결과와 전수 대조한다."""
        rng = random.Random(7)
        for _ in range(60):
            graph, hashes = random_graph(rng, rng.randint(2, 8))
            for source, target in itertools.product(hashes, hashes):
                found = traverse.shortest_path(graph, source, target)
                expected = self.brute_force(graph, source, target)
                if expected is None:
                    self.assertIsNone(found)
                else:
                    self.assertEqual((len(found), "->".join(found)), expected)

    def test_picks_lexicographically_smallest(self):
        """최단 경로가 둘일 때 hash 가 작은 쪽을 지난다."""
        graph = CommitGraph()
        root = graph.add_commit("root", "Alice", 1).hash
        left = graph.add_commit("left", "Alice", 1, [root]).hash
        right = graph.add_commit("right", "Alice", 1, [root]).hash
        merged = graph.add_commit("merge", "Alice", 1, [left, right]).hash
        middle = left if left < right else right
        self.assertEqual(traverse.shortest_path(graph, root, merged),
                         [root, middle, merged])

    def test_same_commit(self):
        graph = CommitGraph()
        only = graph.add_commit("only", "Alice", 1).hash
        self.assertEqual(traverse.shortest_path(graph, only, only), [only])

    def test_no_path_between_separate_roots(self):
        """INIT 직후 만든 브랜치에서 커밋하면 뿌리가 둘이 되어 길이 끊긴다."""
        repo = Repository()
        repo.init("Alice")
        repo.create_branch("feature")
        first = repo.commit("main first").hash
        repo.switch("feature")
        second = repo.commit("feature first").hash
        self.assertIsNone(repo.path(first, second))

    def test_unknown_commit(self):
        repo = Repository()
        repo.init("Alice")
        only = repo.commit("one").hash
        with self.assertRaises(MiniGitError):
            repo.path(only, "zzzzzzz")


class TestAncestors(unittest.TestCase):
    def test_merge_point_counted_once(self):
        graph = CommitGraph()
        root = graph.add_commit("root", "Alice", 1).hash
        left = graph.add_commit("left", "Alice", 1, [root]).hash
        right = graph.add_commit("right", "Alice", 1, [root]).hash
        merged = graph.add_commit("merge", "Alice", 1, [left, right]).hash
        found = [c.hash for c in traverse.ancestors(graph, merged)]
        self.assertEqual(counts(found), {root: 1, left: 1, right: 1})

    def test_root_has_no_ancestors(self):
        graph = CommitGraph()
        root = graph.add_commit("root", "Alice", 1).hash
        self.assertEqual(traverse.ancestors(graph, root), [])

    def test_itself_is_excluded(self):
        graph = CommitGraph()
        root = graph.add_commit("root", "Alice", 1).hash
        child = graph.add_commit("child", "Alice", 1, [root]).hash
        self.assertEqual([c.hash for c in traverse.ancestors(graph, child)],
                         [root])

    def test_reaches_every_ancestor(self):
        """사슬 끝에서 올라가면 앞의 전부가 나온다."""
        graph = CommitGraph()
        chain = []
        for i in range(30):
            parents = [chain[-1]] if chain else []
            chain.append(graph.add_commit(f"c{i}", "Alice", 1, parents).hash)
        found = [c.hash for c in traverse.ancestors(graph, chain[-1])]
        self.assertEqual(found, chain[:-1])


class TestInvertedIndex(unittest.TestCase):
    def test_tokenize_normalizes(self):
        self.assertEqual(tokenize("Add LOGIN feature."), ["add", "login", "feature"])
        self.assertEqual(tokenize("  spaced   out  "), ["spaced", "out"])
        self.assertEqual(tokenize("... ---"), [])

    def test_repeated_word_stored_once(self):
        graph = CommitGraph()
        index = InvertedIndex()
        commit = graph.add_commit("fix fix fix", "Alice", 1)
        index.add(commit)
        self.assertEqual(index.by_keyword["fix"], [commit.hash])

    def test_lookup_is_case_insensitive(self):
        graph = CommitGraph()
        index = InvertedIndex()
        commit = graph.add_commit("Add Login", "Alice", 1)
        index.add(commit)
        self.assertEqual(index.find_keyword("LOGIN"), [commit.hash])

    def test_author_compared_as_written(self):
        graph = CommitGraph()
        index = InvertedIndex()
        commit = graph.add_commit("msg", "Alice", 1)
        index.add(commit)
        self.assertEqual(index.find_author("Alice"), [commit.hash])
        self.assertEqual(index.find_author("alice"), [])

    def test_multi_word_keyword_finds_nothing(self):
        """역색인은 낱말 단위라 두 낱말을 한꺼번에 묻는 건 받지 않는다."""
        graph = CommitGraph()
        index = InvertedIndex()
        index.add(graph.add_commit("add login feature", "Alice", 1))
        self.assertEqual(index.find_keyword("add login"), [])

    def test_returned_list_is_a_copy(self):
        """돌려준 목록을 고쳐도 색인이 망가지지 않는다."""
        graph = CommitGraph()
        index = InvertedIndex()
        commit = graph.add_commit("msg", "Alice", 1)
        index.add(commit)
        index.find_author("Alice").append("zzzzzzz")
        self.assertEqual(index.by_author["Alice"], [commit.hash])


class TestSorting(unittest.TestCase):
    def assert_sorted(self, result, original, key):
        """비내림차순인지, 원소 구성이 그대로인지 확인한다 (sorted() 없이)."""
        for i in range(len(result) - 1):
            self.assertLessEqual(key(result[i]), key(result[i + 1]))
        self.assertEqual(counts(result), counts(original))

    def test_random_inputs(self):
        rng = random.Random(3)
        for _ in range(300):
            data = [rng.randint(0, 50) for _ in range(rng.randint(0, 40))]
            self.assert_sorted(merge_sort(data, key=lambda x: x), data,
                               key=lambda x: x)

    def test_is_stable(self):
        pairs = [("b", 1), ("a", 1), ("c", 0), ("d", 1), ("e", 0)]
        result = merge_sort(pairs, key=lambda p: p[1])
        self.assertEqual([p[0] for p in result], ["c", "e", "b", "a", "d"])

    def test_original_untouched(self):
        data = [3, 1, 2]
        merge_sort(data, key=lambda x: x)
        self.assertEqual(data, [3, 1, 2])

    def test_edge_sizes(self):
        self.assertEqual(merge_sort([], key=lambda x: x), [])
        self.assertEqual(merge_sort([7], key=lambda x: x), [7])


class TestBonusSorting(unittest.TestCase):
    """보너스 3 — 비교용으로 함께 구현한 삽입 정렬과 퀵 정렬."""

    def assert_sorted(self, result, original):
        for i in range(len(result) - 1):
            self.assertLessEqual(result[i], result[i + 1])
        self.assertEqual(counts(result), counts(original))

    def test_random_inputs(self):
        rng = random.Random(5)
        for _ in range(200):
            data = [rng.randint(0, 30) for _ in range(rng.randint(0, 40))]
            for function in (insertion_sort, quick_sort):
                self.assert_sorted(function(data, key=lambda x: x), data)

    def test_insertion_sort_is_stable(self):
        pairs = [("b", 1), ("a", 1), ("c", 0), ("d", 1), ("e", 0)]
        result = insertion_sort(pairs, key=lambda p: p[1])
        self.assertEqual([p[0] for p in result], ["c", "e", "b", "a", "d"])

    def test_quick_sort_is_not_stable(self):
        """퀵 정렬은 값이 같은 원소의 순서를 지키지 않는다.

        지켜 버리면 "안정 정렬이 아니다" 라는 설명이 거짓이 되므로,
        실제로 뒤집히는 입력을 하나 고정해 둔다.
        """
        pairs = [("b", 1), ("a", 1), ("c", 0), ("d", 1), ("e", 0)]
        result = quick_sort(pairs, key=lambda p: p[1])
        self.assertEqual([p[0] for p in result], ["c", "e", "b", "d", "a"])

    def test_originals_untouched(self):
        data = [3, 1, 2]
        insertion_sort(data, key=lambda x: x)
        quick_sort(data, key=lambda x: x)
        self.assertEqual(data, [3, 1, 2])

    def test_quick_sort_hits_recursion_limit_on_sorted_input(self):
        """이미 정렬된 입력은 퀵 정렬의 최악이다 — 깊이가 n 이 되어 멈춘다."""
        with self.assertRaises(RecursionError):
            quick_sort(list(range(2000)), key=lambda x: x)


class TestRepository(unittest.TestCase):
    def setUp(self):
        self.repo = Repository()

    def test_commands_need_init(self):
        for call in (lambda: self.repo.commit("x"),
                     lambda: self.repo.create_branch("x"),
                     lambda: self.repo.switch("x"),
                     lambda: self.repo.log()):
            with self.assertRaises(MiniGitError):
                call()

    def test_init_sets_main_and_head(self):
        self.repo.init("Alice")
        self.assertEqual(self.repo.branches, {"main": None})
        self.assertEqual(self.repo.head, "main")
        self.assertEqual(self.repo.author, "Alice")

    def test_branch_points_at_head_commit(self):
        self.repo.init("Alice")
        first = self.repo.commit("one")
        self.repo.create_branch("feature")
        self.assertEqual(self.repo.branches["feature"], first.hash)

    def test_duplicate_branch_rejected(self):
        self.repo.init("Alice")
        self.repo.create_branch("feature")
        with self.assertRaises(MiniGitError):
            self.repo.create_branch("feature")

    def test_unknown_branch_rejected(self):
        self.repo.init("Alice")
        with self.assertRaises(MiniGitError):
            self.repo.switch("nope")

    def test_commit_moves_only_current_branch(self):
        self.repo.init("Alice")
        first = self.repo.commit("one")
        self.repo.create_branch("feature")
        second = self.repo.commit("two")
        self.assertEqual(self.repo.branches["main"], second.hash)
        self.assertEqual(self.repo.branches["feature"], first.hash)

    def test_config_changes_author_only(self):
        """CONFIG 는 커밋을 남겨 둔 채 작성자만 바꾼다 (미션에 없는 확장)."""
        self.repo.init("Alice")
        first = self.repo.commit("one")
        self.repo.set_author("Bob")
        second = self.repo.commit("two")
        self.assertEqual(first.author, "Alice")
        self.assertEqual(second.author, "Bob")
        self.assertEqual(len(self.repo.graph), 2)
        self.assertEqual([c.hash for c in self.repo.search_author("Alice")],
                         [first.hash])
        self.assertEqual([c.hash for c in self.repo.search_author("Bob")],
                         [second.hash])

    def test_reinit_clears_everything(self):
        self.repo.init("Alice")
        self.repo.commit("one")
        self.repo.init("Bob")
        self.assertEqual(len(self.repo.graph), 0)
        self.assertEqual(self.repo.index.by_keyword, {})
        self.assertEqual(self.repo.index.by_author, {})

    def test_sort_by_date_keeps_creation_order_on_ties(self):
        """같은 초 커밋은 안정 정렬 덕분에 만든 순서가 유지된다."""
        self.repo.init("Alice")
        self.repo.commit("late", timestamp=300)
        self.repo.commit("tie one", timestamp=200)
        self.repo.commit("tie two", timestamp=200)
        self.assertEqual([c.message for c in self.repo.log("date")],
                         ["tie one", "tie two", "late"])

    def test_sort_by_author(self):
        self.repo.init("Carol")
        self.repo.commit("c1")
        self.repo.author = "Alice"
        self.repo.commit("a1")
        self.assertEqual([c.author for c in self.repo.log("author")],
                         ["Alice", "Carol"])

    def test_unknown_sort_key(self):
        self.repo.init("Alice")
        with self.assertRaises(MiniGitError):
            self.repo.log("size")

    def test_search_uses_index_not_a_full_scan(self):
        """커밋 전체를 훑지 않는지, all_commits 를 막아 두고 확인한다."""
        self.repo.init("Alice")
        self.repo.commit("Add login feature")
        self.repo.graph.all_commits = lambda: self.fail("전체 순회가 일어났다")
        self.assertEqual([c.message for c in self.repo.search("login")],
                         ["Add login feature"])
        self.assertEqual([c.message for c in self.repo.search_author("Alice")],
                         ["Add login feature"])

    def test_empty_arguments_rejected(self):
        self.repo.init("Alice")
        for call in (lambda: self.repo.commit(""),
                     lambda: self.repo.search(""),
                     lambda: self.repo.search_author("")):
            with self.assertRaises(MiniGitError):
                call()


class TestCommandLine(unittest.TestCase):
    """main.py 를 실제로 실행해 미션 8절 예시대로 움직이는지 본다."""

    def run_session(self, lines):
        result = subprocess.run(
            [sys.executable, "main.py"],
            input="".join(line + "\n" for line in lines),
            capture_output=True, text=True, cwd=ROOT, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.replace("mini-git> ", "")

    def test_mission_example_session(self):
        out = self.run_session([
            'init "Alice"',
            'commit "Initial commit"',
            'branch feature',
            'switch feature',
            'commit "Add login feature"',
            'switch main',
            'commit "Add payment feature"',
            'search "login"',
            'exit',
        ])
        self.assertIn("Initialized repository.", out)
        self.assertIn("Current branch: main", out)
        self.assertIn("Current user: Alice", out)
        self.assertIn("Created branch: feature", out)
        self.assertIn("Switched to branch: feature", out)
        self.assertIn("Found 1 commit:", out)
        self.assertRegex(out, r"\[main [0-9a-f]{7}\] Initial commit")
        self.assertRegex(out, r"\[feature [0-9a-f]{7}\] Add login feature")

    def test_command_names_ignore_case(self):
        out = self.run_session(['InIt Alice', 'COMMIT first', 'LoG', 'exit'])
        self.assertIn("Initialized repository.", out)
        self.assertRegex(out, r"commit [0-9a-f]{7} \(Alice, "
                              r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\) \[main\]")

    def test_quoted_arguments_keep_spaces(self):
        out = self.run_session(['init "Jane Doe"', 'commit "first work"',
                                'search --author="Jane Doe"', 'exit'])
        self.assertIn("Current user: Jane Doe", out)
        self.assertIn(": first work", out)

    def test_standard_error_messages(self):
        out = self.run_session(['log', 'init Alice', 'switch nope',
                                'ancestors zzzzzzz', 'commit', 'foo', 'exit'])
        self.assertIn("Not initialized.", out)
        self.assertIn("Unknown branch: nope", out)
        self.assertIn("Unknown commit: zzzzzzz", out)
        self.assertIn("Invalid args", out)
        self.assertIn("Unknown command: foo", out)

    def test_unclosed_quote(self):
        out = self.run_session(['init Alice', 'commit "unclosed', 'exit'])
        self.assertIn("Invalid args", out)

    def test_no_path_is_reported(self):
        out = self.run_session(['init Alice', 'branch feature',
                                'commit one', 'switch feature', 'commit two',
                                'log', 'exit'])
        hashes = [line.split()[1] for line in out.splitlines()
                  if line.startswith("commit ")]
        self.assertEqual(len(hashes), 2)
        out2 = self.run_session(['init Alice', 'branch feature',
                                 'commit one', 'switch feature', 'commit two',
                                 'log', 'exit'])
        pair = [line.split()[1] for line in out2.splitlines()
                if line.startswith("commit ")]
        out3 = self.run_session(['init Alice', 'branch feature',
                                 'commit one', 'switch feature', 'commit two',
                                 f'path {pair[0]} {pair[1]}', 'exit'])
        self.assertIn("No path", out3)

    def test_exit_on_end_of_input(self):
        """Ctrl-D 로 입력이 끊겨도 트레이스백 없이 끝난다."""
        result = subprocess.run([sys.executable, "main.py"], input="init Alice",
                                capture_output=True, text=True, cwd=ROOT,
                                timeout=60)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, "")


if __name__ == "__main__":
    unittest.main()
