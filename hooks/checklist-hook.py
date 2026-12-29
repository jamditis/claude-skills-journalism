#!/usr/bin/env python3
"""Run one of the checklist hooks in this directory.

Usage: python3 checklist-hook.py <hook>.md

The checklists are written for Claude, not for a parser. This script decides
whether a checklist applies to the current event, then points Claude at it. The
hook file's frontmatter sets the event and the filters:

- match_patterns: phrases in a prompt (UserPromptSubmit)
- content_pattern: regular expression for the text just written (PostToolUse)
- watch_files: files that must exist in the project (SessionStart)

It never blocks. A payload it cannot use exits 0 without output.
"""
import datetime
import json
import re
import sys
from pathlib import Path

PROSE = {".md", ".markdown", ".txt", ".html", ".htm"}
# Project documentation, not copy for readers.
NOT_COPY = {"readme", "changelog", "agents", "claude", "claude.local", "skill",
            "contributing", "license", "lessons", "requirements"}
SKIP_DIRS = {".git", ".claude", ".codex", ".agents", "node_modules", "venv", ".venv", "vendor"}


def read_frontmatter(path):
    """Read the flat keys and lists that the hook files use."""
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    meta, key = {}, None
    for line in lines[1:]:
        if line == "---":
            break
        item = re.match(r"\s+- (.+)", line)
        pair = re.match(r"(\w+):\s*(.*)", line)
        if item and key:
            meta.setdefault(key, []).append(item[1].strip().strip("\"'"))
        elif pair:
            key = pair[1]
            if pair[2]:
                meta[key] = pair[2].strip().strip("'")
    return meta


def is_copy(file_path):
    # A worktree under .claude/worktrees/<name>/ is a checkout, not a tool folder.
    path = Path(re.sub(r".*/\.(claude|codex)/worktrees/[^/]+/", "", file_path.replace("\\", "/")))
    return (path.suffix.lower() in PROSE
            and path.stem.lower() not in NOT_COPY
            and not SKIP_DIRS.intersection(path.parts))


def edited_copy(transcript):
    """Return the last piece of copy edited since the user's latest prompt."""
    lines = Path(transcript).read_text(encoding="utf-8").splitlines()
    for line in reversed(lines):
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        content = (entry.get("message") or {}).get("content")
        blocks = [b for b in content if isinstance(b, dict)] if isinstance(content, list) else []
        if entry.get("type") == "user" and not any(b.get("type") == "tool_result" for b in blocks):
            return None
        for block in blocks:
            if block.get("type") == "tool_use" and block.get("name") in ("Write", "Edit"):
                file_path = (block.get("input") or {}).get("file_path", "")
                if is_copy(file_path):
                    return file_path
    return None


def edited_lines(file_path, new_text):
    """Return every full line that holds the new text: its markup can be outside the edit."""
    try:
        text = Path(file_path).read_text(encoding="utf-8")
    except (OSError, ValueError):
        return ""
    if new_text not in text or not new_text:  # A deletion leaves no text to find.
        return text
    return "\n".join(re.findall(rf"^.*{re.escape(new_text)}.*$", text, re.M))


def build_output(hook_file, payload):
    meta = read_frontmatter(hook_file)
    event = meta["event"]
    if payload.get("hook_event_name") != event:
        return None
    follow = f"Read {hook_file} if you have not read it in this session, and follow it."

    if event == "PostToolUse":
        tool_input = payload.get("tool_input") or {}
        file_path = tool_input.get("file_path", "")
        # The old text counts too: an edit can delete the alt text of an image.
        changed = "\n".join(tool_input.get(key) or "" for key in ("content", "old_string", "new_string"))
        if is_copy(file_path) and payload.get("tool_name") == "Edit":
            changed += "\n" + edited_lines(file_path, tool_input.get("new_string") or "")
        if not is_copy(file_path) or not re.search(meta.get("content_pattern", ""), changed, re.M):
            return None
        note = (f"{meta['name']} applies to the change in {file_path}. {follow} "
                "Report real findings only; say nothing if there are none.")
    elif event == "UserPromptSubmit":
        prompt = payload.get("prompt", "")
        if not any(re.search(rf"(?<!\w){re.escape(phrase)}(?!\w)", prompt, re.I)
                   for phrase in meta["match_patterns"]):
            return None
        note = f"{meta['name']} may apply to this prompt. {follow}"
    elif event == "SessionStart":
        root = Path(payload.get("cwd") or ".")
        found = [name for name in meta["watch_files"] if (root / name).is_file()]
        if not found:
            return None
        today = datetime.date.today().strftime("%A, %Y-%m-%d")
        note = f"Today is {today}. Deadline files in this project: {', '.join(found)}. {follow}"
    elif event == "Stop":
        file_path = edited_copy(payload["transcript_path"])
        if not file_path:
            return None
        # A message to the user. Context for Claude here would start another turn.
        return {"systemMessage": f"Before you publish {Path(file_path).name}: check accuracy, "
                                 f"fairness, legal risk, style, and metadata. Checklist: {hook_file}"}
    else:
        return None
    return {"hookSpecificOutput": {"hookEventName": event, "additionalContext": note}}


def main():
    try:
        payload = json.loads(sys.stdin.buffer.read())
        output = build_output(Path(sys.argv[1]).resolve(), payload)
    except Exception as error:  # A reminder must never stop the session.
        print(f"checklist-hook: {error!r}", file=sys.stderr)
        return 0
    if output:
        print(json.dumps(output))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
