#!/usr/bin/env python3
"""Lessons about skills, shared by all of a user's projects.

One JSON file for each skill in ~/.claude/skill-lessons/.
"""

import os
import re
import sys
import uuid

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from autocontext import claude_dir, locked, now_iso, read_json, write_json, write_text


def store_dir():
    return os.path.join(claude_dir(), "skill-lessons")


def store_lock():
    return locked(os.path.join(store_dir(), "lock"))


def skill_key(name):
    """The skill's own name, without a plugin or directory prefix."""
    key = name.split(":")[-1]
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", key):
        raise ValueError(f"not a skill name: {name!r}")
    return key


def load_lessons(skill):
    path = os.path.join(store_dir(), f"{skill_key(skill)}.json")
    return read_json(path, {}, dict).get("lessons", [])


def save_lessons(skill, lessons):
    """Call with the store lock held."""
    key = skill_key(skill)
    write_json(os.path.join(store_dir(), f"{key}.json"), {"skill": key, "lessons": lessons})


def skills():
    if not os.path.isdir(store_dir()):
        return []
    names = sorted(n[:-5] for n in os.listdir(store_dir()) if n.endswith(".json"))
    return [n for n in names
            if "skill" in read_json(os.path.join(store_dir(), f"{n}.json"), {}, dict)]


def promote_lesson(lesson, skill, project_name):
    """Copy a project lesson into the store. A second project confirms the first."""
    with store_lock():
        lessons = load_lessons(skill)
        for known in lessons:
            if known["text"].strip().lower() == lesson["text"].strip().lower():
                known["source_projects"] = sorted({*known.get("source_projects", []), project_name})
                save_lessons(skill, lessons)
                return False
        stamp = now_iso()
        lessons.append({
            "id": "skill_lesson_" + uuid.uuid4().hex[:8],
            "text": lesson["text"],
            "confidence": lesson.get("confidence", 0.7),
            "validated_count": lesson.get("validated_count", 0),
            "source_projects": [project_name],
            "created": stamp,
            "last_validated": lesson.get("last_validated", stamp),
            "folded": False,
        })
        save_lessons(skill, lessons)
        return True


def eligible_lessons(skill, min_confidence, min_validations):
    return [
        l for l in load_lessons(skill)
        if not l.get("folded")
        and l.get("confidence", 0) >= min_confidence
        and l.get("validated_count", 0) >= min_validations
    ]


def mark_folded(skill, lesson_ids, backup):
    """Record that lessons are now part of the skill file, and which backup precedes them."""
    with store_lock():
        lessons = load_lessons(skill)
        for lesson in lessons:
            if lesson["id"] in lesson_ids:
                lesson.update(folded=True, folded_in=backup)
        save_lessons(skill, lessons)


def unfold(skill, backup):
    with store_lock():
        lessons = load_lessons(skill)
        for lesson in lessons:
            if lesson.get("folded_in") == backup:
                lesson.update(folded=False, folded_in=None)
        save_lessons(skill, lessons)
