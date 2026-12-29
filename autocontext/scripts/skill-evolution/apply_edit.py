#!/usr/bin/env python3
"""Replace a skill file, with a backup that rollback can restore."""

import os
import re
from datetime import datetime, timezone

from store import claude_dir, mark_folded, skill_key, store_dir, unfold, write_text


def backup_dir():
    return os.path.join(store_dir(), "backups")


def find_skill_path(skill):
    """The skill file Claude Code loads: the user's own copy first, then an installed plugin's.

    An installed plugin's file is replaced when the plugin updates.
    """
    key = skill_key(skill)
    own = os.path.join(claude_dir(), "skills", key, "SKILL.md")
    if os.path.isfile(own):
        return own
    found = []
    for root, _, files in os.walk(os.path.join(claude_dir(), "plugins", "cache")):
        if os.path.basename(root) == key and "SKILL.md" in files:
            found.append(os.path.join(root, "SKILL.md"))
    return max(found, key=os.path.getmtime) if found else None


def apply_edit(skill, skill_path, content, lesson_ids):
    """Back up the skill file, write the new content, and mark the lessons as folded."""
    key = skill_key(skill)
    with open(skill_path, encoding="utf-8") as handle:
        original = handle.read()
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%f")
    backup = f"{key}@{stamp}.md"
    os.makedirs(backup_dir(), exist_ok=True)
    write_text(os.path.join(backup_dir(), backup), original)
    write_text(os.path.realpath(skill_path), content)
    mark_folded(key, lesson_ids, backup)
    return os.path.join(backup_dir(), backup)


def rollback(skill, skill_path):
    """Restore the newest backup and make its lessons available again."""
    key = skill_key(skill)
    names = os.listdir(backup_dir()) if os.path.isdir(backup_dir()) else []
    backups = sorted(n for n in names if re.fullmatch(re.escape(key) + r"@\w+\.md", n))
    if not backups:
        return None
    path = os.path.join(backup_dir(), backups[-1])
    with open(path, encoding="utf-8") as handle:
        write_text(os.path.realpath(skill_path), handle.read())
    unfold(key, backups[-1])
    os.unlink(path)
    return backups[-1]
