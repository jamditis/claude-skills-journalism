"""Check when checklist-hook.py points Claude at a checklist."""

import json
from pathlib import Path
import subprocess
import sys

import pytest

HOOKS = Path(__file__).resolve().parents[1]


def run(name, payload):
    result = subprocess.run(
        [sys.executable, str(HOOKS / "checklist-hook.py"), str(HOOKS / f"{name}.md")],
        input=payload if isinstance(payload, str) else json.dumps(payload),
        capture_output=True, text=True, timeout=5)
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout) if result.stdout else None


def write(path, content):
    return {"hook_event_name": "PostToolUse", "tool_name": "Write",
            "tool_input": {"file_path": path, "content": content}}


def prompt(text):
    return {"hook_event_name": "UserPromptSubmit", "prompt": text}


def context(output):
    return output["hookSpecificOutput"]["additionalContext"]


def test_every_checklist_loads_for_its_event():
    """Each hook file names an event that the script supports."""
    samples = {
        "PostToolUse": write("/work/story.md", '# Story\n"Yes," she said of 15% https://example.com'),
        "UserPromptSubmit": prompt("There is a bug in the op-ed page"),
    }
    executable = {path.stem for path in HOOKS.glob("*.py")}
    checked = 0
    for path in HOOKS.glob("*.md"):
        text = path.read_text(encoding="utf-8")
        event = text.split("\nevent: ")[1].split("\n")[0]
        if "checklist-hook.py" not in text or path.stem in executable or event not in samples:
            continue
        output = run(path.stem, samples[event])
        assert output["hookSpecificOutput"]["hookEventName"] == event
        assert str(path) in context(output)
        checked += 1
    assert checked == 11


@pytest.mark.parametrize("path", [
    "/work/app.py", "/work/data.json", "/work/README.md", "/work/node_modules/x/notes.md"])
def test_files_that_are_not_copy_pass(path):
    assert run("ap-style-check", write(path, "The mayor stated that.")) is None


def test_copy_in_a_worktree_is_checked():
    worktree = "/work/.claude/worktrees/draft"
    assert run("ap-style-check", write(f"{worktree}/story.md", "The mayor stated that."))
    assert run("ap-style-check", write(f"{worktree}/vendor/notes.md", "Text.")) is None


def test_content_filter():
    assert run("archive-reminder", write("/work/story.md", "No links here.")) is None
    edit = {"hook_event_name": "PostToolUse", "tool_name": "Edit",
            "tool_input": {"file_path": "/work/story.md", "new_string": "See https://example.com."}}
    assert "archive-reminder" in context(run("archive-reminder", edit))


def test_edit_that_deletes_alt_text():
    edit = {"hook_event_name": "PostToolUse", "tool_name": "Edit", "tool_input": {
        "file_path": "/work/story.html", "old_string": ' alt="The mayor at the hearing"', "new_string": ""}}
    assert "accessibility-check" in context(run("accessibility-check", edit))


@pytest.mark.parametrize("old, new, name", [
    ("full report on housing costs", "click here", "accessibility-check"),
    ("The mayor at the hearing", "", "accessibility-check"),
    ("housing costs", "rents", "archive-reminder"),
])
def test_edit_inside_markup(tmp_path, old, new, name):
    story = tmp_path / "story.md"
    page = 'Intro.\n<a href="https://example.com">full report on housing costs</a>\n<img src="a.jpg" alt="The mayor at the hearing">\n'
    story.write_text(page.replace(old, new))
    edit = {"hook_event_name": "PostToolUse", "tool_name": "Edit",
            "tool_input": {"file_path": str(story), "old_string": old, "new_string": new}}
    assert name in context(run(name, edit))


def test_edit_inside_markup_with_repeated_text(tmp_path):
    story = tmp_path / "story.md"
    story.write_text('To read it, click here.\n<a href="https://example.com">click here</a>\n')
    edit = {"hook_event_name": "PostToolUse", "tool_name": "Edit",
            "tool_input": {"file_path": str(story), "old_string": "full report", "new_string": "click here"}}
    assert "accessibility-check" in context(run("accessibility-check", edit))


def test_edit_away_from_markup_passes(tmp_path):
    story = tmp_path / "story.md"
    story.write_text("New intro.\nSee https://example.com.\n")
    edit = {"hook_event_name": "PostToolUse", "tool_name": "Edit",
            "tool_input": {"file_path": str(story), "old_string": "Intro", "new_string": "New intro"}}
    assert run("archive-reminder", edit) is None


def test_paraphrased_sources_are_checked():
    story = write("/work/story.md", "The mayor said the plan would cost more, and two council members agreed.")
    assert "source-diversity-check" in context(run("source-diversity-check", story))


@pytest.mark.parametrize("text, name, fires", [
    ("The page is broken", "bug-report-detector", True),
    ("The app crashes when I save", "bug-report-detector", True),
    ("Add a prefix to each name", "bug-report-detector", False),
    ("Draft a newsletter about housing", "copywriting-preflight", True),
    ("Build a newsletter signup form", "copywriting-preflight", False),
])
def test_prompt_phrases(text, name, fires):
    assert bool(run(name, prompt(text))) is fires


def test_deadline_files(tmp_path):
    payload = {"hook_event_name": "SessionStart", "cwd": str(tmp_path)}
    assert run("deadline-tracker", payload) is None
    (tmp_path / "deadlines.md").write_text("**Due:** Friday")
    assert "deadlines.md" in context(run("deadline-tracker", payload))


def test_publish_reminder_covers_only_the_current_turn(tmp_path):
    def entry(kind, content):
        return json.dumps({"type": kind, "message": {"content": content}})

    edit = [{"type": "tool_use", "name": "Write", "input": {"file_path": "/work/story.md"}}]
    transcript = tmp_path / "session.jsonl"
    payload = {"hook_event_name": "Stop", "transcript_path": str(transcript)}
    turn = [entry("user", "Write the story"), entry("assistant", edit),
            entry("user", [{"type": "tool_result", "content": "ok"}])]

    transcript.write_text("\n".join(turn))
    output = run("pre-publish-checklist", payload)
    assert "story.md" in output["systemMessage"]
    assert "decision" not in output

    transcript.write_text("\n".join([*turn, entry("user", "Thanks")]))
    assert run("pre-publish-checklist", payload) is None


@pytest.mark.parametrize("payload", ["", "{", "[]", "{}"])
def test_unusable_payload_passes(payload):
    assert run("ap-style-check", payload) is None
