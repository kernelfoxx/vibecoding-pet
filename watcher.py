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
        self.title = ""
        self.model = ""
        self.files = set()    # read since the last prompt

    def busy(self, now):
        return self.action not in ("wait", "ask") and now - self.last < STALE_AFTER


class Watcher:
    def __init__(self, logs=LOGS, clock=time.time):
        self.logs = logs
        self.clock = clock
        self.offsets = {}
        self.sessions = {}
        self.events = []      # ("done" | "ask", chat title), taken by take_events()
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
        session.last = max(session.last, ts)
        if event["type"] == "user":
            if not event.get("isMeta"):
                self._user(session, msg.get("content"))
        else:
            self._assistant(session, msg, ts)

    @staticmethod
    def _user(session, content):
        blocks = [{"type": "text", "text": content}] if isinstance(content, str) else content or []
        blocks = [b for b in blocks if isinstance(b, dict)]
        text = next((b.get("text") or "" for b in blocks if b.get("type") == "text"), "")
        if text.startswith("[Request interrupted"):
            session.action = "wait"
        elif any(b.get("type") == "tool_result" for b in blocks):
            if session.action == "ask":
                session.action = "think"    # the question was answered
        elif blocks:
            session.action = "think"
            session.files.clear()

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
            before = session.action
            session.action = ACTIONS.get(name, "think" if before == "wait" else before)
            if session.action == "ask" and before != "ask":
                self._announce("ask", session, ts)
        if msg.get("stop_reason") == "end_turn" and session.action != "wait":
            session.action = "wait"
            self._announce("done", session, ts)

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
            "model": pretty_model(latest.model) if latest else "Claude",
            "tokens": sum(self.tokens.values()),
            "edits": len(self.edits),
            "busy": len([s for s in busy if not s.subagent]),
        }
