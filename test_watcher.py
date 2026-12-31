import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from watcher import TESTS, Watcher, pretty_model

NOW = datetime(2026, 6, 15, 12, 0).timestamp()


class WatcherTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.now = NOW
        self.w = Watcher(self.dir, lambda: self.now)
        self.n = 0

    def add(self, kind, content, chat="a", stop=None, mid=None, tokens=0, ago=0, **extra):
        self.n += 1
        ts = datetime.fromtimestamp(self.now - ago, timezone.utc).isoformat().replace("+00:00", "Z")
        event = {"type": kind, "timestamp": ts, **extra, "message": {
            "id": mid or f"m{self.n}", "model": "claude-opus-5-6", "content": content,
            "stop_reason": stop, "usage": {"output_tokens": tokens}}}
        self.raw(event, chat)

    def raw(self, event, chat="a"):
        path = self.dir / f"{chat}.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(event) + "\n")

    def tool(self, name, **kw):
        self.add("assistant", [{"type": "tool_use", "name": name, "id": f"t{self.n}"}], stop="tool_use", **kw)

    def end(self, **kw):
        self.add("assistant", [{"type": "text", "text": "ok"}], stop="end_turn", **kw)

    def action(self):
        self.w.poll()
        return self.w.snapshot()["action"]

    def test_empty(self):
        self.assertEqual(self.action(), "idle")

    def test_turn(self):
        self.raw({"type": "custom-title", "customTitle": "My chat"})
        self.add("user", "hi")
        self.assertEqual(self.action(), "think")
        self.tool("Edit")
        self.assertEqual(self.action(), "code")
        self.add("user", [{"type": "tool_result"}])
        self.assertEqual(self.action(), "code")
        self.end()
        self.end()
        self.assertEqual(self.action(), "wait")
        self.assertEqual(self.w.take_events(), [("done", "My chat")])
        self.assertEqual(self.w.take_events(), [])

    def test_busy_chat_beats_finished_one(self):
        self.tool("Bash", chat="a")
        self.add("user", "hi", chat="b")
        self.end(chat="b")
        self.assertEqual(self.action(), "run")
        self.assertEqual(self.w.snapshot()["busy"], 1)

    def test_long_command_is_not_sleep(self):
        self.tool("Bash")
        self.w.poll()
        self.now += 10 * 60
        self.assertEqual(self.action(), "run")
        self.now += 15 * 60
        self.assertEqual(self.action(), "idle")

    def test_interrupt_is_not_done(self):
        for content in ("[Request interrupted by user]", [{"type": "text", "text": "[Request interrupted by user]"}]):
            self.tool("Bash")
            self.add("user", content)
            self.assertEqual(self.action(), "wait")
        self.assertEqual(self.w.take_events(), [])

    def test_digging_through_many_files(self):
        def read(path):
            self.add("assistant", [{"type": "tool_use", "name": "Read", "id": f"t{self.n}", "input": {"file_path": path}}])
            self.w.poll()
            return self.w.snapshot()["digging"]
        self.add("user", "hi")
        self.assertEqual([read(p) for p in "aabcde"], [False] * 5 + [True])     # the same file counts once
        self.tool("Edit")
        self.w.poll()
        self.assertFalse(self.w.snapshot()["digging"])
        self.assertTrue(read("a"))
        self.end()
        self.add("user", "next")
        self.assertFalse(read("a"))

    def test_failed_tests(self):
        def turn(*runs):
            self.add("user", "fix it")
            for command, error, out in runs:
                name = f"run{self.n}"
                self.add("assistant", [{"type": "tool_use", "name": "Bash", "id": name, "input": {"command": command}}])
                self.add("user", [{"type": "tool_result", "tool_use_id": name, "is_error": error, "content": out}])
            self.end()
            self.w.poll()
            return self.w.take_events()[0][0]
        bad, good = ("cd app && pytest -q", True, "Exit code 1\n1 failed, 3 passed"), ("pytest", False, "4 passed")
        self.assertEqual(turn(bad), "failed")
        self.assertEqual(turn(), "done")                    # already told about it
        self.assertEqual(turn(bad, good), "done")
        self.assertEqual(turn(good, bad, ("ls", False, "")), "failed")
        self.assertEqual(turn(("pytest | tail -3", False, "== 2 failed, 1 passed ==")), "failed")
        self.assertEqual(turn(("cargo test", False, "test result: ok. 5 passed; 0 failed")), "done")
        self.assertEqual(turn(("pytest", True, "The user doesn't want to proceed")), "done")
        self.assertEqual(turn(("ls nope", True, "Exit code 2")), "done")
        self.assertEqual(turn(("pytest", True, [{"type": "text", "text": "Exit code 1\nboom"}])), "failed")

    def test_what_counts_as_tests(self):
        for command in ("npm test", "npm run test -- --ci", "python -m unittest", "python3 -X utf8 -m pytest tests", "CI=1 npx jest",
                        "py test_pet.py", "go test ./...", "./gradlew test", "ls; uv run pytest", ".venv/bin/pytest -x",
                        r"C:\Python312\python.exe -m unittest"):
            self.assertTrue(TESTS.search(command), command)
        for command in ("grep pytest README.md", "pip install pytest", "cat test_pet.py", "npm run testbed", "git commit -m 'npm test'",
                        "python make_tests.txt", "echo go test"):
            self.assertFalse(TESTS.search(command), command)

    def test_question(self):
        self.tool("AskUserQuestion")
        self.assertEqual(self.action(), "ask")
        self.assertEqual(self.w.take_events(), [("ask", "")])
        self.add("user", [{"type": "tool_result"}])
        self.assertEqual(self.action(), "think")

    def test_old_and_subagent_ends_are_silent(self):
        self.add("user", "hi", ago=600)
        self.end(ago=500)
        self.add("user", "hi", chat="s/subagents/x")
        self.end(chat="s/subagents/x")
        self.w.poll()
        self.assertEqual(self.w.take_events(), [])

    def test_tokens_count_each_message_once_and_only_today(self):
        self.end(mid="x", tokens=5)
        self.end(mid="x", tokens=9)
        self.end(mid="old", tokens=100, ago=24 * 3600)
        self.w.poll()
        self.assertEqual(self.w.snapshot()["tokens"], 9)

    def test_half_written_and_broken_lines(self):
        path = self.dir / "a.jsonl"
        self.tool("Edit")
        whole = path.read_bytes()
        path.write_bytes(b"not json\n[1]\n" + whole[:40])
        self.assertEqual(self.action(), "idle")
        path.write_bytes(b"not json\n[1]\n" + whole)
        self.assertEqual(self.action(), "code")

    def test_model_names(self):
        self.assertEqual(pretty_model("claude-opus-5-6"), "Opus 5.6")
        self.assertEqual(pretty_model("claude-haiku-5-5-20260101"), "Haiku 5.5")
        self.assertEqual(pretty_model("claude-sonnet-5-20260101"), "Sonnet 5")
        self.assertEqual(pretty_model(""), "Claude")


if __name__ == "__main__":
    unittest.main()
