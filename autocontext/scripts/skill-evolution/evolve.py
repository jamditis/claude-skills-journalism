#!/usr/bin/env python3
"""Command line for /autocontext:evolve and for promotion in /autocontext:review.

    evolve.py promote SKILL --project NAME     (lesson JSON on stdin)
    evolve.py eligible                         skills with lessons ready to fold in
    evolve.py apply SKILL --file NEW --ids ID [ID ...]
    evolve.py rollback SKILL
    evolve.py export --file PATH
    evolve.py import --file PATH
"""

import argparse
import json
import sys

from apply_edit import apply_edit, find_skill_path, rollback
from store import eligible_lessons, promote_lesson, read_json, skills
from sync import export_all, import_lessons
from autocontext import StateError, global_config_path, number, section


def run(args):
    if args.action == "eligible":
        learning = section(read_json(global_config_path(), {}, dict), "skill_learning")
        limits = (number(learning, "evolution_confidence", 0.85, 0, 1),
                  number(learning, "evolution_min_validations", 3, 0, 1000))
        ready = {skill: eligible_lessons(skill, *limits) for skill in skills()}
        return {skill: {"skill_file": find_skill_path(skill), "lessons": lessons}
                for skill, lessons in ready.items() if lessons}
    if args.action == "export":
        export_all(args.file)
        return {"exported": args.file}
    if args.action == "import":
        return import_lessons(args.file)
    if args.action == "promote":
        return {"promoted": promote_lesson(json.load(sys.stdin), args.skill, args.project)}
    path = find_skill_path(args.skill)
    if path is None:
        raise ValueError(f"no installed skill named {args.skill}")
    if args.action == "rollback":
        backup = rollback(args.skill, path)
        if backup is None:
            raise ValueError(f"no backup for {args.skill}")
        return {"restored": path, "from": backup}
    with open(args.file, encoding="utf-8") as handle:
        return {"updated": path, "backup": apply_edit(args.skill, path, handle.read(), args.ids)}


def main():
    parser = argparse.ArgumentParser(description="Fold lessons into skill files.")
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("eligible")
    for name in ("promote", "apply", "rollback"):
        action = actions.add_parser(name)
        action.add_argument("skill")
        if name == "promote":
            action.add_argument("--project", required=True)
        if name == "apply":
            action.add_argument("--file", required=True)
            action.add_argument("--ids", nargs="+", required=True)
    for name in ("export", "import"):
        actions.add_parser(name).add_argument("--file", required=True)
    try:
        print(json.dumps(run(parser.parse_args()), indent=2, ensure_ascii=False))
    except (StateError, ValueError, OSError) as error:
        print(f"autocontext: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
