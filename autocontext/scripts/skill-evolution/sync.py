#!/usr/bin/env python3
"""Move skill lessons between machines as one JSON file.

An import is a union: new lessons are added, and for a known lesson the higher
count, higher confidence, and newer date win. A second import of the same file
changes nothing.
"""

import os

from store import load_lessons, now_iso, read_json, save_lessons, skills, store_lock, write_json


def export_all(path):
    write_json(path, {"exported": now_iso(), "skills": {s: load_lessons(s) for s in skills()}})


def import_lessons(path):
    """Return {skill: {"added": n, "merged": n}}."""
    if not os.path.isfile(path):
        raise ValueError(f"no such file: {path}")
    summary = {}
    for skill, incoming in read_json(path, {}, dict).get("skills", {}).items():
        with store_lock():
            lessons = load_lessons(skill)
            known = {l["id"]: l for l in lessons}
            counts = {"added": 0, "merged": 0}
            for lesson in incoming:
                mine = known.get(lesson["id"])
                if mine is None:
                    # A fold describes the skill file on the machine that made it
                    lessons.append(dict(lesson, folded=False, folded_in=None))
                    counts["added"] += 1
                    continue
                for field, empty in (("validated_count", 0), ("confidence", 0), ("last_validated", "")):
                    mine[field] = max(mine.get(field, empty), lesson.get(field, empty))
                mine["source_projects"] = sorted(
                    {*mine.get("source_projects", []), *lesson.get("source_projects", [])})
                counts["merged"] += 1
            save_lessons(skill, lessons)
        summary[skill] = counts
    return summary
