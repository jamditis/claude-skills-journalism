"""The /autocontext:evolve command line: promote, fold, roll back, export, import."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "skill-evolution" / "evolve.py"
LESSON = {"id": "l1", "text": "Set a User-Agent", "confidence": 0.9, "validated_count": 4}


class Machine:
    def __init__(self, base):
        self.home = base
        self.skill = base / "skills" / "web-scraping" / "SKILL.md"
        self.skill.parent.mkdir(parents=True)
        self.skill.write_text("original\n")

    def run(self, *args, stdin=None, ok=True):
        done = subprocess.run([sys.executable, str(SCRIPT), *map(str, args)],
                              input=stdin and json.dumps(stdin), capture_output=True, text=True,
                              env={**os.environ, "CLAUDE_CONFIG_DIR": str(self.home)})
        assert (done.returncode == 0) is ok, done.stderr
        return json.loads(done.stdout) if ok else done.stderr

    def promote(self, project, lesson=LESSON):
        return self.run("promote", "dev-toolkit:web-scraping", "--project", project, stdin=lesson)["promoted"]

    def ready(self):
        return self.run("eligible").get("web-scraping", {}).get("lessons", [])


@pytest.fixture
def machine(tmp_path):
    return Machine(tmp_path / "one")


def test_promotion_joins_the_same_lesson_from_two_projects(machine):
    assert machine.promote("a") is True
    assert machine.promote("b") is False
    machine.promote("a", {**LESSON, "text": "Too new", "validated_count": 1})
    (lesson,) = machine.ready()
    assert lesson["source_projects"] == ["a", "b"]


def test_rollback_restores_the_file_and_its_lessons(machine, tmp_path):
    machine.promote("a")
    draft = tmp_path / "draft.md"
    draft.write_text("evolved\n")
    machine.run("apply", "web-scraping", "--file", draft, "--ids", machine.ready()[0]["id"])
    assert machine.skill.read_text() == "evolved\n" and machine.ready() == []
    machine.run("rollback", "web-scraping")
    assert machine.skill.read_text() == "original\n" and len(machine.ready()) == 1
    assert "no backup" in machine.run("rollback", "web-scraping", ok=False)


def test_a_second_import_changes_nothing(machine, tmp_path):
    machine.promote("a")
    export = tmp_path / "export.json"
    machine.run("export", "--file", export)
    other = Machine(tmp_path / "two")
    assert other.run("import", "--file", export) == {"web-scraping": {"added": 1, "merged": 0}}
    before = other.ready()
    assert other.run("import", "--file", export) == {"web-scraping": {"added": 0, "merged": 1}}
    assert other.ready() == before and before[0]["validated_count"] == 4


def test_an_import_keeps_the_stronger_evidence_of_both_machines(machine, tmp_path):
    machine.promote("a")
    export = tmp_path / "export.json"
    machine.run("export", "--file", export)
    data = json.loads(export.read_text())
    data["skills"]["web-scraping"][0].update(
        confidence=0.95, validated_count=2, source_projects=["b"])
    export.write_text(json.dumps(data))
    machine.run("import", "--file", export)
    (lesson,) = machine.ready()
    assert (lesson["confidence"], lesson["validated_count"]) == (0.95, 4)
    assert lesson["source_projects"] == ["a", "b"]


def test_a_path_is_not_a_skill_name(machine):
    assert "not a skill name" in machine.run("promote", "../../x", "--project", "a", stdin=LESSON, ok=False)
