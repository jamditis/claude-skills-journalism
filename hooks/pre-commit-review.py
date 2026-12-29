#!/usr/bin/env python3
"""PreToolUse hook: show Claude the diff that a `git commit` will capture.

The diff is advisory. If the commit removes a line that reads like a safety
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
VALUE_OPTIONS = {"-m", "-F", "-C", "-c", "-t", "--message", "--file", "--author", "--date",
                 "--template", "--trailer", "--fixup", "--squash", "--reuse-message",
                 "--reedit-message", "--cleanup", "--pathspec-from-file"}


def segments(command):
    """Split a command into simple commands, without redirections."""
    lexer = shlex.shlex(command.replace("\\\n", " "), posix=True, punctuation_chars="();<>|&\n")
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    lexer.commenters = ""
    part, skip_target = [], False
    for token in lexer:
        if skip_target and token.strip("\n"):
            skip_target = False
        elif not token.strip("<>&|") and set(token) & set("<>"):
            if part and part[-1].isdigit():  # The 2 in 2>&1
                part.pop()
            skip_target = True
        elif not token.strip("();|&\n"):
            yield part
            part, skip_target = [], False
        else:
            part.append(token)
    yield part


def find_commit(command, cwd):
    """Return (directory, commit arguments, commands that stage files) or None."""
    try:
        parts = list(segments(command))
    except ValueError:  # Quoting that shlex cannot follow: review every change.
        return (cwd, ["-a"], []) if re.search(r"\bgit\b[^\n]*\bcommit\b", command) else None
    staging, start = [], cwd
    for words in parts:
        while words and re.match(r"\w+=", words[0]):
            words = words[1:]
        if words[:1] == ["cd"] and len(words) == 2:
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
        elif words[:1] == ["commit"]:
            # A directory such as "$REPO" is not expanded here.
            return directory if os.path.isdir(directory) else start, words[1:], staging
    return None


def reads_working_tree(args):
    """Tell whether the commit can take unstaged changes. None means a dry run."""
    broad = False
    words = iter(args)
    for word in words:
        if word == "--dry-run":
            return None
        if word in VALUE_OPTIONS:
            next(words, None)
        elif word.startswith("--"):
            broad |= word == "--all"
        elif word.startswith("-"):
            flags = re.match(r"-([^mFCct]*)([mFCct]?)(.*)", word)
            broad |= "a" in flags[1]
            if flags[2] and not flags[3]:
                next(words, None)
        else:
            broad = True  # A named path
    return broad


def git(directory, *args):
    result = subprocess.run(["git", "-C", directory, *args], capture_output=True, text=True,
                            encoding="utf-8", errors="replace", timeout=8)
    if result.returncode:
        raise RuntimeError(result.stderr.strip())
    return result.stdout


def read_diffs(directory, args, staging):
    """Return an opening note and the diffs that the commit can capture."""
    broad = reads_working_tree(args)
    if broad is None:
        return "", []
    diff = ["diff", "--no-color", "--no-ext-diff"]
    has_head = git(directory, "rev-list", "--all", "--max-count=1").strip()
    if broad and has_head:
        diffs = [git(directory, *diff, "HEAD")]
    else:
        diffs = [git(directory, *diff, "--cached")]
        if staging:  # Kept apart: an unstaged edit can hide a staged one.
            diffs.append(git(directory, *diff))
    if not staging:
        return "", diffs
    new_files = git(directory, "ls-files", "--others", "--exclude-standard")
    note = ("This command changes the index first, so the diff is an estimate:\n"
            + "\n".join(staging) + f"\nUntracked files:\n{new_files or 'none'}\n")
    return note, diffs


def removed_guardrails(diff):
    lines = diff.splitlines()
    added = {line[1:].strip() for line in lines if line.startswith("+")}
    return [line[1:].strip() for line in lines
            if line.startswith("-") and not line.startswith("--- ")
            and GUARDRAIL.search(line) and line[1:].strip() not in added]


def build_output(payload):
    if payload.get("tool_name") != "Bash":
        return None
    command = (payload.get("tool_input") or {}).get("command", "")
    commit = find_commit(command, payload.get("cwd") or os.getcwd())
    note, diffs = read_diffs(*commit) if commit else ("", [])
    text = note + "".join(diffs)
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
            "This commit removes text that reads like a safety rule:\n"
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
