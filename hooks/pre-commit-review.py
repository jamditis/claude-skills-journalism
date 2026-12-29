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
OPERATORS = {"&&", "||", ";", "|", "&", "(", ")", "\n"}
VALUE_OPTIONS = {"-m", "-F", "-C", "-c", "-t", "--message", "--file", "--author", "--date",
                 "--template", "--trailer", "--fixup", "--squash", "--reuse-message",
                 "--reedit-message", "--cleanup", "--pathspec-from-file"}


def segments(command):
    lexer = shlex.shlex(command.replace("\\\n", " "), posix=True, punctuation_chars="();<>|&\n")
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    lexer.commenters = ""
    part = []
    for token in lexer:
        if token in OPERATORS or not token.strip("();|&\n"):
            yield part
            part = []
        else:
            part.append(token)
    yield part


def find_commit(command, cwd):
    """Return (directory, commit arguments, staged by this command) or None."""
    try:
        parts = list(segments(command))
    except ValueError:  # Quoting that shlex cannot follow: review the likely diff.
        is_commit = re.search(r"\bgit\b[^\n]*\bcommit\b", command)
        return (cwd, [], "git add" in command) if is_commit else None
    stages = False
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
        if words[:1] == ["add"]:
            stages = True
        elif words[:1] == ["commit"]:
            return directory, words[1:], stages
    return None


def parse_arguments(args):
    """Return (commits all tracked files, named paths, dry run)."""
    everything, paths, dry_run = False, [], False
    words = iter(args)
    for word in words:
        if word == "--":
            paths.extend(words)
        elif word in VALUE_OPTIONS:
            next(words, None)
        elif word.startswith("--"):
            everything |= word == "--all"
            dry_run |= word == "--dry-run"
        elif word.startswith("-"):
            flags = re.match(r"-([^mFCct]*)([mFCct]?)(.*)", word)
            everything |= "a" in flags[1]
            if flags[2] and not flags[3]:
                next(words, None)
        else:
            paths.append(word)
    return everything, paths, dry_run


def git(directory, *args):
    result = subprocess.run(["git", "-C", directory, *args], capture_output=True, text=True,
                            encoding="utf-8", errors="replace", timeout=8)
    return result.stdout if result.returncode == 0 else None


def read_diff(directory, args, stages):
    everything, paths, dry_run = parse_arguments(args)
    if dry_run:
        return ""
    diff = ["diff", "--no-color", "--no-ext-diff"]
    output = None
    if everything or stages or paths:
        output = git(directory, *diff, "HEAD", "--", *paths)
    if not output:  # A plain commit, or the first commit in a repository.
        output = git(directory, *diff, "--cached") or ""
    if stages:
        new_files = git(directory, "ls-files", "--others", "--exclude-standard") or ""
        if new_files:
            output = f"Untracked files that this command may add:\n{new_files}\n{output}"
    return output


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
    diff = read_diff(*commit) if commit else ""
    if not diff.strip():
        return None
    lines = diff.splitlines()
    shown = "\n".join(lines[:MAX_LINES])[:MAX_CHARS]
    if len(shown) < len("\n".join(lines)):
        shown += f"\n[Cut here. The full diff has {len(lines)} lines.]"
    output = {"hookEventName": "PreToolUse", "additionalContext": f"{CHECKLIST}\n\n{shown}"}
    removed = removed_guardrails(diff)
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
