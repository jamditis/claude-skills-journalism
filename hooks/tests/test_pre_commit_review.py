"""Check which diff pre-commit-review.py shows, and when it asks."""

import json
from pathlib import Path
import subprocess
import sys

import pytest

HOOK = Path(__file__).resolve().parents[1] / "pre-commit-review.py"


def git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


@pytest.fixture
def repo(tmp_path):
    git(tmp_path, "init", "-q")
    git(tmp_path, "config", "user.name", "Test")
    git(tmp_path, "config", "user.email", "test@example.com")
    (tmp_path / "rules.txt").write_text("Do not push to main.\nkeep\n")
    (tmp_path / "other.txt").write_text("one\n")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-qm", "start")
    return tmp_path


def run(cwd, command, tool="Bash"):
    payload = {"tool_name": tool, "cwd": str(cwd), "tool_input": {"command": command}}
    result = subprocess.run([sys.executable, str(HOOK)], input=json.dumps(payload),
                            capture_output=True, text=True, timeout=10)
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)["hookSpecificOutput"] if result.stdout else None


@pytest.mark.parametrize("command", [
    "git status", "git log --grep commit", "echo git commit", "git commit --dry-run"])
def test_other_commands_pass(repo, command):
    (repo / "other.txt").write_text("two\n")
    git(repo, "add", ".")
    assert run(repo, command) is None


def test_staged_and_unstaged_changes_are_labelled(repo):
    (repo / "other.txt").write_text("staged\n")
    git(repo, "add", ".")
    (repo / "rules.txt").write_text("Do not push to main.\nunstaged\n")
    output = run(repo, 'git commit -m "All about -a" 2>&1')
    staged, unstaged = output["additionalContext"].split("Unstaged changes (they may not be in this commit):")
    assert "+staged" in staged and "+unstaged" in unstaged
    assert "permissionDecision" not in output


@pytest.mark.parametrize("command", [
    "git commit -am 'Change'", "git commit -am x 2>&1 | tail -5", "git commit -am x > /dev/null",
    'cd "$REPO" && git commit -am x', "git commit -aF - <<'EOF'\nmessage\nEOF",
    "git add -A && git commit -m \"$(cat <<'EOF'\nFix the \"old cache\" bug\nEOF\n)\"", "git commit --all -m x", "git commit other.txt -m x",
    "git commit --pathspec-from-file=paths -m x", "cd . > /dev/null && git commit -am x",
    "git add -A && git commit -m x", "git add . \ngit commit -m \"$(cat <<'EOF'\nDon't \"stop\"\nEOF\n)\""])
def test_commit_forms_show_unstaged_changes(repo, command):
    (repo / "other.txt").write_text("two\n")
    assert "+two" in run(repo, command)["additionalContext"]


def test_other_directory(repo):
    (repo / "other.txt").write_text("two\n")
    git(repo, "add", ".")
    for command in (f"cd {repo} && git commit -m x", f"git -C {repo} commit -m x"):
        assert "+two" in run("/", command)["additionalContext"]


def test_new_files_and_long_diffs(repo):
    (repo / "new.txt").write_text("new\n")
    (repo / "other.txt").write_text("line\n" * 900)
    text = run(repo, "git add -A && git commit -m x")["additionalContext"]
    assert "full diff has" in text
    assert len(text) < 10000
    (repo / "other.txt").write_text("one\n")
    assert "new.txt" in run(repo, "git add -A && git commit -m x")["additionalContext"]


def test_removed_safety_rule_asks(repo):
    (repo / "rules.txt").write_text("keep\n")
    output = run(repo, "git commit -am x")
    assert output["permissionDecision"] == "ask"
    assert "Do not push to main." in output["permissionDecisionReason"]

    (repo / "rules.txt").write_text("keep\nDo not push to main.\n")
    assert "permissionDecision" not in run(repo, "git commit -am x")


def test_safety_rule_copied_to_another_file_asks(repo):
    (repo / "rules.txt").write_text("keep\n")
    (repo / "other.txt").write_text("one\nDo not push to main.\n")
    assert run(repo, "git commit -am x")["permissionDecision"] == "ask"


def test_renamed_file_keeps_its_safety_rule(repo):
    git(repo, "mv", "rules.txt", "policy.txt")
    assert "permissionDecision" not in run(repo, "git commit -m x")


def test_directory_change_in_a_subshell_ends_with_it(repo, tmp_path_factory):
    elsewhere = tmp_path_factory.mktemp("elsewhere")
    (repo / "other.txt").write_text("two\n")
    for command in (f"(cd {elsewhere} && true); git commit -am x",
                    f"(cd {elsewhere} && true)>/dev/null; git commit -am x",
                    f"cd {elsewhere} && (cd {repo} && diff <(cat a) <(cat b); git commit -am x)",
                    f"echo $(cd {elsewhere} && (cd / && pwd)) && git commit -am x",
                    f"cd {elsewhere} && (cd {repo} && git commit -am x)"):
        assert "+two" in run(repo, command)["additionalContext"]


def test_staged_removal_that_the_working_tree_hides(repo):
    (repo / "rules.txt").write_text("keep\n")
    git(repo, "add", "rules.txt")
    (repo / "rules.txt").write_text("keep\nDo not push to main.\n")
    (repo / "other.txt").write_text("two\n")
    for command in ("git add other.txt && git commit -m x",
                    "git commit -m \"$(cat <<'EOF'\nFix the \"old cache\" bug\nEOF\n)\""):
        output = run(repo, command)
        assert output["permissionDecision"] == "ask"
        assert "+two" in output["additionalContext"]


def test_removal_in_the_same_command_is_named(repo):
    text = run(repo, "git rm rules.txt && git commit -m x")["additionalContext"]
    assert "git rm rules.txt" in text


def test_first_commit(tmp_path):
    git(tmp_path, "init", "-q")
    (tmp_path / "a.txt").write_text("first\n")
    git(tmp_path, "add", ".")
    assert "+first" in run(tmp_path, "git commit -am x")["additionalContext"]
