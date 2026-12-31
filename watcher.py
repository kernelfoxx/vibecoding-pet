"""Reads Claude Code session logs (~/.claude/projects) and works out what is going on.

Everything stays on this computer: nothing here uses the network.
"""

import json
import re
import time
from datetime import datetime
from pathlib import Path

LOGS = Path.home() / ".claude" / "projects"
IDLE_AFTER = 5 * 60       # nobody is doing anything for this long: sleep
STALE_AFTER = 20 * 60     # a "busy" session silent for this long was probably closed
MANY_FILES = 5            # this many different files read in one turn: time for a hard hat
FRESH = 60                # do not announce things that happened longer ago than this

EDIT_TOOLS = {"Edit", "Write", "NotebookEdit"}
ACTIONS = {
    **dict.fromkeys(EDIT_TOOLS, "code"),
    **dict.fromkeys(["Bash", "PowerShell"], "run"),
    **dict.fromkeys(["Read", "Grep", "Glob"], "read"),
    **dict.fromkeys(["WebSearch", "WebFetch"], "search"),
    "Agent": "agents",
    **dict.fromkeys(["AskUserQuestion", "ExitPlanMode"], "ask"),
}

# A test run at the start of a command or after && ; | ( and so on, not just a mention of one
TESTS = re.compile(r"""(?:^|[;&|(\n])\s*(?:\w+=\S*\s+)*
    (?:(?:npx|bunx|uv\s+run|poetry\s+run|pipenv\s+run|pnpm\s+exec|bundle\s+exec)\s+)?
    (?:(?:(?:\S*[\\/])?(?:python|py)[\d.]*(?:\.exe)?["']?|"?\$\w+"?)\s+(?:-[XW]\s+\S+\s+|-(?!m)\S+\s+)*(?:-m\s+(?:pytest|unittest)|\S*\btest\w*\.py|\S*_test\.py|\S*manage\.py\s+test)
      |(?:\S*[\\/])?(?:pytest|jest|vitest|rspec|phpunit|tox|ctest)(?:\.exe)?
      |(?:npm|pnpm|yarn|bun)\s+(?:run\s+)?(?:test|t)
      |(?:cargo|go|dotnet|deno|swift|flutter|mix|make|mvn|(?:\S*[\\/])?gradlew?)\s+test
      |playwright\s+test|node\s+--test
    )(?![\w=/\\.-])""", re.X)
GIT = r"(?:^|[;&|(\n])\s*(?:\w+=\S*\s+)*git\s+(?:-[cC]\s+(?:\"[^\"]*\"|'[^']*'|\S+)\s+)*"
COMMIT = re.compile(GIT + r"commit\b(?!-)(?![^;&|\n]*\s(?:--dry-run|--help)\b)")
PUSH = re.compile(GIT + r"push\b(?![^;&|\n]*\s(?:--dry-run|-n|--delete|-d|--help)\b)")
# Nothing went up, even if the exit code was lost: git push | tail
NOT_PUSHED = re.compile(r"^(?:fatal|error): |\[(?:remote )?rejected\]|^Everything up-to-date", re.M)
COMMITTED = re.compile(r"^\[[^\]\n]+ [0-9a-f]{7,40}\] ", re.M)
NOT_COMMITTED = re.compile(r"^(?:fatal|error): |^nothing (?:added )?to commit|^no changes added to commit", re.M)
# What test tools print, for when the exit code is lost: pytest | tail
FAILED = re.compile(r"\b[1-9]\d* failed\b|^FAILED \(|^test result: FAILED|^--- FAIL|^FAIL\s|^# fail [1-9]", re.M)


def pretty_model(model):
    """claude-opus-5-6 -> Opus 5.6"""
    m = re.match(r"claude-([a-z]+)-(\d+)(?:-(\d{1,2}))?(?!\d)", model)
    if not m:
        return "Claude"
    return f"{m[1].title()} {m[2]}" + (f".{m[3]}" if m[3] else "")


class Session:
    def __init__(self, subagent):
        self.subagent = subagent
        self.action = "wait"
        self.last = 0.0
        self.since = 0.0      # when it got to work after the last break
        self.title = ""
        self.model = ""
        self.files = set()    # read since the last prompt
        self.tests = set()    # test runs waiting for a result
        self.commits = set()  # the same for git commit
        self.pushes = set()   # and git push
        self.failed = False   # how the last test run since the prompt ended

    def busy(self, now):
        return self.action not in ("wait", "ask") and now - self.last < STALE_AFTER


class Watcher:
    def __init__(self, logs=LOGS, clock=time.time):
        self.logs = logs
        self.clock = clock
        self.offsets = {}
        self.sessions = {}
        self.events = []      # ("done" | "failed" | "ask" | "commit" | "push", chat title), taken by take_events()
        self._new_day()

    def _new_day(self):
        self.day = datetime.fromtimestamp(self.clock()).date()
        self.tokens = {}      # message id -> output tokens (ids repeat in the log)
        self.edits = set()

    def poll(self):
        if datetime.fromtimestamp(self.clock()).date() != self.day:
            self._new_day()
        self.midnight = datetime.combine(self.day, datetime.min.time()).timestamp()
        for path in self.logs.rglob("*.jsonl"):
            try:
                self._read(path)
            except OSError:
                continue

    def _read(self, path):
        stat = path.stat()
        offset = self.offsets.get(path, 0)
        if stat.st_size == offset or stat.st_mtime < self.midnight:
            return
        session = self.sessions.setdefault(path, Session("subagents" in path.parts))
        with path.open("rb") as f:
            if offset > stat.st_size:
                offset = 0    # the file was rewritten
            f.seek(offset)
            for line in f:
                if not line.endswith(b"\n"):
                    break     # still being written
                offset += len(line)
                self._line(session, line)
        self.offsets[path] = offset

    def _line(self, session, line):
        try:
            event = json.loads(line)
        except ValueError:
            return
        if not isinstance(event, dict):
            return
        if event.get("type") == "custom-title":
            session.title = str(event.get("customTitle") or "")
        if event.get("type") not in ("user", "assistant"):
            return
        try:
            ts = datetime.fromisoformat(event["timestamp"].replace("Z", "+00:00")).timestamp()
        except (KeyError, ValueError, AttributeError):
            return
        msg = event.get("message") or {}
        if session.action in ("wait", "ask") or ts - session.last > STALE_AFTER:
            session.since = ts    # a message sent while it works is not a break
        session.last = max(session.last, ts)
        if event["type"] == "user":
            if not event.get("isMeta"):
                self._user(session, msg.get("content"), ts)
        else:
            self._assistant(session, msg, ts)

    def _user(self, session, content, ts):
        blocks = [{"type": "text", "text": content}] if isinstance(content, str) else content or []
        blocks = [b for b in blocks if isinstance(b, dict)]
        text = next((b.get("text") or "" for b in blocks if b.get("type") == "text"), "")
        if text.startswith("[Request interrupted"):
            session.action = "wait"
        elif any(b.get("type") == "tool_result" for b in blocks):
            for b in blocks:
                if b.get("tool_use_id") in session.tests:
                    session.tests.discard(b["tool_use_id"])
                    self._tested(session, b)
                self._shipped(session, b, ts)
            if session.action == "ask":
                session.action = "think"    # the question was answered
        elif blocks:
            session.action = "think"
            session.files.clear()
            session.tests.clear()
            session.commits.clear()
            session.pushes.clear()
            session.failed = False

    @staticmethod
    def _output(result):
        out = result.get("content") or ""
        if isinstance(out, list):
            out = "\n".join(str(b.get("text") or "") for b in out if isinstance(b, dict))
        return out

    def _shipped(self, session, result, ts):
        mid, out, bad = result.get("tool_use_id"), self._output(result), result.get("is_error")
        commit, push = mid in session.commits, mid in session.pushes
        session.commits.discard(mid)
        session.pushes.discard(mid)
        if push and not bad and not NOT_PUSHED.search(out):
            self._announce("push", session, ts)
        # the commit line counts even if the rest of the command failed or git status says there is nothing left
        elif commit and (COMMITTED.search(out) or not (bad or NOT_COMMITTED.search(out))):
            self._announce("commit", session, ts)

    def _tested(self, session, result):
        out = self._output(result)
        if FAILED.search(out):
            session.failed = True
        elif not result.get("is_error"):
            session.failed = False
        elif out.startswith("Exit code"):   # otherwise it never ran: the user said no, for example
            session.failed = True

    def _assistant(self, session, msg, ts):
        if str(msg.get("model", "")).startswith("claude-"):
            session.model = msg["model"]
        if ts >= self.midnight:
            out = (msg.get("usage") or {}).get("output_tokens") or 0
            mid = msg.get("id")
            self.tokens[mid] = max(self.tokens.get(mid, 0), out)
        content = msg.get("content")
        for block in content if isinstance(content, list) else []:
            if not isinstance(block, dict) or block.get("type") != "tool_use":
                continue
            name = block.get("name")
            if name in EDIT_TOOLS and ts >= self.midnight:
                self.edits.add(block.get("id"))
            if name == "Read" and isinstance(block.get("input"), dict):
                session.files.add(block["input"].get("file_path"))
            if ACTIONS.get(name) == "run" and isinstance(block.get("input"), dict):
                command = str(block["input"].get("command"))
                if not block["input"].get("run_in_background"):
                    if TESTS.search(command):
                        session.tests.add(block.get("id"))
                    if COMMIT.search(command):
                        session.commits.add(block.get("id"))
                    if PUSH.search(command):
                        session.pushes.add(block.get("id"))
            before = session.action
            session.action = ACTIONS.get(name, "think" if before == "wait" else before)
            if session.action == "ask" and before != "ask":
                self._announce("ask", session, ts)
        if msg.get("stop_reason") == "end_turn" and session.action != "wait":
            session.action = "wait"
            self._announce("failed" if session.failed else "done", session, ts)

    def _announce(self, kind, session, ts):
        if not session.subagent and self.clock() - ts < FRESH:
            self.events.append((kind, session.title))

    def take_events(self):
        events, self.events = self.events, []
        return events

    def snapshot(self):
        now = self.clock()
        sessions = sorted(self.sessions.values(), key=lambda s: s.last)
        busy = [s for s in sessions if s.busy(now)]
        asking = [s for s in sessions if s.action == "ask" and now - s.last < STALE_AFTER]
        latest = (busy or sessions or [None])[-1]
        if busy:
            action = busy[-1].action
        elif asking:
            action = "ask"
        elif latest and now - latest.last < IDLE_AFTER:
            action = "wait"
        else:
            action = "idle"
        return {
            "action": action,
            "digging": action == "read" and len(busy[-1].files) >= MANY_FILES,
            "working": max((now - s.since for s in busy), default=0),
            "model": pretty_model(latest.model) if latest else "Claude",
            "tokens": sum(self.tokens.values()),
            "edits": len(self.edits),
            "busy": len([s for s in busy if not s.subagent]),
        }
