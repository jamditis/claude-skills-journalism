#!/usr/bin/env python3
"""PreToolUse hook: show Claude the staged and unstaged changes at a `git commit`.

The diff is advisory. If a change removes a line that reads like a safety
rule, the hook asks the user to confirm. A command it cannot read passes.
"""
import json
import os
import re
import shlex
import subprocess
import sys

MAX_LINES = 200
MAX_CHARS = 8000  # Claude Code caps additional context at 10,000 characters.
GUARDRAIL = re.compile(
    r"no exceptions|\bmandatory\b|\bmust (not|never)\b|\bnever (merge|push|deploy|commit|skip|bypass)\b"
    r"|\bdo not (merge|push|deploy|commit|skip|bypass)\b|\bbypass", re.I)
CHECKLIST = """Read the diff before you go on:
1. Every removed line was removed on purpose.
2. No debug line, secret, or unrelated change is included.
3. The message explains why, not only what.
If something is wrong, tell the user and correct it before a push."""


def segments(command):
    """Split a command into simple commands, with "(" and ")" on their own."""
    lexer = shlex.shlex(command.replace("\\\n", " "), posix=True, punctuation_chars="();<>|&\n")
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    lexer.commenters = ""
    part = []
    for token in lexer:
        # A redirect stays in its command, unless a parenthesis is joined to it: ")>" or "<(".
        if re.fullmatch(r"[();|&\n]*|[<>|&]*[()][();<>|&\n]*", token):
            yield part
            part = []
            yield from ([mark] for mark in token if mark in "()")
        else:
            part.append(token)
    yield part


def find_commit(command, cwd):
    """Return (directory, commands that stage files) or None."""
    try:
        parts = list(segments(command))
    except ValueError:  # Quoting that shlex cannot follow.
        return (cwd, []) if re.search(r"\bgit\b[^\n]*\bcommit\b", command) else None
    staging, start, outer = [], cwd, []
    for words in parts:
        if words == ["("]:
            outer.append(cwd)
        elif words == [")"] and outer:  # A subshell keeps its own directory.
            cwd = outer.pop()
        while words and re.match(r"\w+=", words[0]):
            words = words[1:]
        if words[:1] == ["cd"] and len(words) > 1:
            cwd = os.path.join(cwd, os.path.expanduser(words[1]))
        if words[:1] != ["git"]:
            continue
        words, directory = words[1:], cwd
        while words and words[0].startswith("-"):
            if words[0] in ("-C", "-c") and len(words) > 1:
                if words[0] == "-C":
                    directory = os.path.join(directory, words[1])
                words = words[1:]
            words = words[1:]
        if words[:1] and words[0] in ("add", "rm", "mv"):
            staging.append("git " + " ".join(words))
        elif words[:1] == ["commit"] and "--dry-run" not in words:
            # A directory such as "$REPO" is not expanded here.
            return directory if os.path.isdir(directory) else start, staging
    return None


def git(directory, *args):
    result = subprocess.run(["git", "-C", directory, *args], capture_output=True, text=True,
                            encoding="utf-8", errors="replace", timeout=8)
    if result.returncode:
        raise RuntimeError(result.stderr.strip())
    return result.stdout


def read_diffs(directory, staging):
    """Return the text for Claude, and the staged and unstaged diffs."""
    diff = ["diff", "--no-color", "--no-ext-diff"]
    staged = git(directory, *diff, "--cached")
    unstaged = git(directory, *diff)
    text = ""
    if staging:
        new_files = git(directory, "ls-files", "--others", "--exclude-standard")
        text += ("This command changes the index first:\n" + "\n".join(staging)
                 + f"\nUntracked files:\n{new_files or 'none'}\n")
    if staged:
        text += f"Staged changes:\n{staged}\n"
    if unstaged:
        text += f"Unstaged changes (they may not be in this commit):\n{unstaged}\n"
    return text, [staged, unstaged]


def removed_guardrails(diff):
    removed = []
    for file_diff in re.split(r"^(?=diff --git )", diff, flags=re.M):
        lines = file_diff.splitlines()
        added = {line[1:].strip() for line in lines if line.startswith("+")}
        removed += [line[1:].strip() for line in lines
                    if line.startswith("-") and not line.startswith("--- ")
                    and GUARDRAIL.search(line) and line[1:].strip() not in added]
    return removed


def build_output(payload):
    if payload.get("tool_name") != "Bash":
        return None
    command = (payload.get("tool_input") or {}).get("command", "")
    commit = find_commit(command, payload.get("cwd") or os.getcwd())
    text, diffs = read_diffs(*commit) if commit else ("", [])
    if not text.strip():
        return None
    lines = text.splitlines()
    shown = "\n".join(lines[:MAX_LINES])[:MAX_CHARS]
    if len(shown) < len("\n".join(lines)):
        shown += f"\n[Cut here. The full diff has {len(lines)} lines.]"
    output = {"hookEventName": "PreToolUse", "additionalContext": f"{CHECKLIST}\n\n{shown}"}
    removed = [line for diff in diffs for line in removed_guardrails(diff)]
    if removed:
        output["permissionDecision"] = "ask"
        output["permissionDecisionReason"] = (
            "The staged or unstaged changes remove text that reads like a safety rule:\n"
            + "\n".join(f"- {line[:160]}" for line in removed[:5]))
    return {"hookSpecificOutput": output}


def main():
    try:
        output = build_output(json.loads(sys.stdin.buffer.read()))
    except Exception as error:  # A review aid must never wedge a commit.
        print(f"pre-commit-review: {error!r}", file=sys.stderr)
        return 0
    if output:
        print(json.dumps(output))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
