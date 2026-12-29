---
description: Set the user's autocontext defaults for all projects, such as how many lessons load and which prompts count as corrections
disable-model-invocation: true
---

Write the user's defaults to `~/.claude/autocontext.json`, or to `$CLAUDE_CONFIG_DIR/autocontext.json` if that variable is set. This command is optional: each setting has a default. It does not turn autocontext on. Only `/autocontext:init` does that, for one project at a time.

If the file exists, read it first and offer its values as the current answers.

## Questions

Ask with AskUserQuestion, four questions in each call.

**First call**

1. **Name on your lessons?** A name or username. It goes into `lessons.json`, which other people can read, so do not suggest an email address. → `identity`
2. **How many lessons load at the start of a session?**
   - Few: `max_session_lessons` 5, `confidence_threshold` 0.7
   - Balanced (default): 15 and 0.3
   - Many: 25 and 0.1
3. **Which prompts count as corrections?** → `correction_sensitivity`
   - `low`: "no, use X", "that's wrong", "don't do that", "stop doing"
   - `medium` (default): also "the correct way", "you forgot", "instead, use"
   - `high`: also "actually", "remember that", "keep in mind"
4. **Repeat a lesson when a command or file path contains one of its tags?** → `pretooluse_hook`
   - `enabled` (default): each lesson at most once in a session
   - `errors_only`: only the categories `bug-fix` and `gotcha`
   - `disabled`

**Second call**

5. **When does an unused lesson start to lose confidence?** After 30, 60 (default), 120, or 180 days. Then it loses 0.1 for each 30 days. → `staleness_days`
6. **Which checks run after a tool call?** (multi-select)
   - Test files with an assertion that is always true → `builtin_rules.no_assert_true`
   - Test files where no test name mentions an error or edge case → `builtin_rules.no_happy_path_only`
   - Test and build commands that take much longer than their first run → `performance_baselines`
7. **Write `playbook.md`, a readable copy of the lessons?** → `playbook_generation`: `auto` (default), `manual` (only after `/autocontext:review`), or `disabled`
8. **Collect lessons about skills?** → `skill_learning`
   - No (default): `{"enabled": false}`
   - Yes: `{"enabled": true, "scope": "all"}`, or a list of skill names as `scope`. The defaults for `/autocontext:evolve` are `"evolution_confidence": 0.85` and `"evolution_min_validations": 3`.

## Save

Write only the values that differ from the defaults:

```json
{
  "identity": "sam",
  "correction_sensitivity": "high",
  "builtin_rules": {"no_happy_path_only": false},
  "skill_learning": {"enabled": true, "scope": "all"}
}
```

A project's `.autocontext/config.json` takes the same keys and wins over this file. `baseline_commands` is a list of the commands to time, for a project whose test command is not one of the common ones.

Show the saved values, and name `/autocontext:init` for the current project if it is not enabled there.
