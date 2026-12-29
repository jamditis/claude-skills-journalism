#!/usr/bin/env bash
# Structural validator for superjawn skill ports.
#
# Usage:
#   superjawn/scripts/validate-skill.sh                    # validate all ported skills
#   superjawn/scripts/validate-skill.sh <name> [<name>...] # validate specific skills
#
# Per skill, in order:
#   1. SKILL.md exists
#   2. Frontmatter: `name:` matches directory, non-empty `description:`
#   3. Attribution block: required substrings present, block sits immediately after
#      frontmatter close (no blank line between --- and <!--)
#   4. Cross-refs: superjawn:<x> must resolve to a ported skill (SKILL.md must exist,
#      not just the directory); superpowers:<x> must NOT be a ported skill (dual-namespace
#      strict), if ported, the reference must use superjawn:<x> instead; superpowers:<x>
#      is allowed only when <x> is an upstream skill or upstream agent
#   5. Supporting files: a file under skills/<name>/ other than SKILL.md is either
#      byte-identical to upstream, or listed in supporting_file_overrides with the
#      reason it differs or exists only here. An entry for a file that is gone fails.
#
# Skill-rename support: when a port renames the local skill from its upstream name
# (e.g. using-superpowers → using-superjawn), set `upstream_name` in the manifest
# entry so check 5 resolves upstream files at $UPSTREAM_DIR/skills/$upstream_name/
# instead of $UPSTREAM_DIR/skills/$name/. Defaults to the local name when absent.
#
# Reads superjawn/scripts/skills-manifest.json for per-skill configuration.
# Exits with the number of failures (capped at 255 per shell convention).

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SUPERJAWN_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
SKILLS_DIR="$SUPERJAWN_DIR/skills"
MANIFEST="$SCRIPT_DIR/skills-manifest.json"
UPSTREAM_DIR="${SUPERJAWN_UPSTREAM_DIR:-$HOME/.claude/plugins/cache/claude-plugins-official/superpowers/7.1.0}"

# Verify dependencies.
if ! command -v jq &>/dev/null; then
  echo "error: jq is required but not found in PATH" >&2
  exit 2
fi

if [[ ! -f "$MANIFEST" ]]; then
  echo "error: manifest not found at $MANIFEST" >&2
  exit 2
fi

if ! jq empty "$MANIFEST" 2>/dev/null; then
  echo "error: manifest is not valid JSON: $MANIFEST" >&2
  exit 2
fi

if [[ ! -d "$UPSTREAM_DIR" ]]; then
  echo "error: upstream cache not found at $UPSTREAM_DIR" >&2
  echo "set SUPERJAWN_UPSTREAM_DIR or install claude-plugins-official/superpowers" >&2
  exit 2
fi

errors=0
checked=0

fail() {
  local name="$1" check="$2" msg="$3"
  printf 'FAIL  %-32s  [%-22s]  %s\n' "$name" "$check" "$msg"
  errors=$((errors + 1))
}

pass() {
  local name="$1" check="$2" msg="$3"
  printf 'pass  %-32s  [%-22s]  %s\n' "$name" "$check" "$msg"
}

# Extract frontmatter block (between the first two `---` lines).
extract_frontmatter() {
  awk '
    BEGIN { in_fm = 0; seen = 0 }
    /^---$/ {
      if (!seen) { in_fm = 1; seen = 1; next }
      else if (in_fm) { exit }
    }
    in_fm { print }
  ' "$1"
}

# Extract every `<plugin>:<name>` cross-reference token from a file.
extract_crossrefs() {
  grep -oE '(superjawn|superpowers):[a-z][a-z0-9_-]*' "$1" | sort -u || true
}

check_skill() {
  local name="$1"
  local skill_md="$SKILLS_DIR/$name/SKILL.md"

  # ------------------------------------------------------------------ #
  # Check 1: SKILL.md exists.                                           #
  # ------------------------------------------------------------------ #
  if [[ ! -f "$skill_md" ]]; then
    fail "$name" "structure" "SKILL.md missing at $skill_md"
    return
  fi

  # ------------------------------------------------------------------ #
  # Check 1b: Skill must be declared in the manifest.                   #
  # A skill present in skills/ but absent from the manifest would       #
  # silently inherit empty overrides, the manifest is                  #
  # the authoritative registry so an undeclared skill is always a fail. #
  # ------------------------------------------------------------------ #
  local in_manifest
  in_manifest="$(jq -r --arg s "$name" '.skills | has($s)' "$MANIFEST")"
  if [[ "$in_manifest" != "true" ]]; then
    fail "$name" "manifest" "skill is in skills/ but not declared in skills-manifest.json"
    return
  fi

  # Resolve the upstream skill directory name. Local name and upstream name match
  # by default, but a port that renames (e.g. using-superpowers → using-superjawn)
  # sets `upstream_name` in the manifest so supporting-file lookups still
  # find the right upstream files.
  local upstream_name
  upstream_name="$(jq -r --arg s "$name" '.skills[$s].upstream_name // $s' "$MANIFEST")"

  # ------------------------------------------------------------------ #
  # Check 2: Frontmatter shape.                                         #
  # ------------------------------------------------------------------ #
  if ! head -1 "$skill_md" | grep -qx -- '---'; then
    fail "$name" "structure" "first line is not '---' (no opening frontmatter delimiter)"
    return
  fi

  local fm
  fm="$(extract_frontmatter "$skill_md")"
  if [[ -z "$fm" ]]; then
    fail "$name" "structure" "frontmatter is empty or unterminated"
    return
  fi
  if ! grep -qx -- "name: $name" <<<"$fm"; then
    fail "$name" "structure" "frontmatter 'name' field does not match directory ($name)"
  else
    pass "$name" "structure" "frontmatter ok"
  fi
  if ! grep -qE '^description: .+$' <<<"$fm"; then
    fail "$name" "structure" "frontmatter missing non-empty 'description' field"
  fi

  # ------------------------------------------------------------------ #
  # Check 3: Attribution block content and position.                    #
  # ------------------------------------------------------------------ #
  local attr_ok=true

  # Required substrings.
  local required_substrings=(
    "obra/superpowers"
    "MIT-licensed"
    "copyright 2025 Jesse Vincent"
    "copyright 2026 Joe Amditis"
    "See CREDITS.md"
    "Adapted from obra/superpowers"
  )
  for substr in "${required_substrings[@]}"; do
    if ! grep -qF "$substr" "$skill_md"; then
      fail "$name" "attribution" "attribution block missing required text: '$substr'"
      attr_ok=false
    fi
  done

  # Block must sit immediately after frontmatter close --- (no blank line between).
  # The line after the closing --- must be <!--.
  local line_after_fm_close
  line_after_fm_close="$(awk '
    /^---$/ { count++; if (count == 2) { getline; print; exit } }
  ' "$skill_md")"
  if [[ "$line_after_fm_close" != "<!--" ]]; then
    fail "$name" "attribution" "attribution block does not immediately follow frontmatter close --- (found: $(printf '%q' "$line_after_fm_close"))"
    attr_ok=false
  fi

  if [[ "$attr_ok" == true ]]; then
    pass "$name" "attribution" "attribution block ok"
  fi

  # ------------------------------------------------------------------ #
  # Check 4: Cross-reference namespace strict (dual-namespace rule).    #
  # ------------------------------------------------------------------ #
  local crossref_ok=true
  local ref plugin target
  while IFS= read -r ref; do
    [[ -z "$ref" ]] && continue
    plugin="${ref%%:*}"
    target="${ref#*:}"

    if [[ "$plugin" == "superjawn" ]]; then
      # Must resolve to a ported skill with an actual SKILL.md (not just a directory).
      [[ "$target" == "$name" ]] && continue
      if [[ ! -f "$SKILLS_DIR/$target/SKILL.md" ]]; then
        fail "$name" "cross-ref" "superjawn:$target does not resolve (no SKILL.md at $SKILLS_DIR/$target/SKILL.md)"
        crossref_ok=false
      fi
    elif [[ "$plugin" == "superpowers" ]]; then
      # Dual-namespace strict: if <target> has been ported, must use superjawn:<target>.
      if [[ -d "$SKILLS_DIR/$target" ]]; then
        fail "$name" "cross-ref" "superpowers:$target should be superjawn:$target (skill has been ported)"
        crossref_ok=false
      # Otherwise must exist upstream as a skill or an agent.
      elif [[ ! -d "$UPSTREAM_DIR/skills/$target" && ! -f "$UPSTREAM_DIR/agents/$target.md" ]]; then
        fail "$name" "cross-ref" "superpowers:$target does not resolve (no upstream skill or agent)"
        crossref_ok=false
      fi
    fi
  done < <(extract_crossrefs "$skill_md")

  if [[ "$crossref_ok" == true ]]; then
    pass "$name" "cross-ref" "all cross-refs resolve"
  fi

  # ------------------------------------------------------------------ #
  # Check 5: Supporting files walk.                                     #
  # ------------------------------------------------------------------ #
  local supporting_ok=true
  local overrides_json
  overrides_json="$(jq -r --arg s "$name" '.skills[$s].supporting_file_overrides // {}' "$MANIFEST")"

  while IFS= read -r local_file; do
    local rel_path="${local_file#$SKILLS_DIR/$name/}"
    [[ "$rel_path" == "SKILL.md" ]] && continue

    local upstream_file="$UPSTREAM_DIR/skills/$upstream_name/$rel_path"
    local in_overrides
    in_overrides="$(jq -r --arg f "$rel_path" 'has($f)' <<<"$overrides_json")"

    if [[ "$in_overrides" == "true" ]]; then
      pass "$name" "supporting-files" "$rel_path: documented difference ok"
    elif [[ ! -f "$upstream_file" ]]; then
      fail "$name" "supporting-files" "$rel_path is not in upstream and has no supporting_file_overrides entry"
      supporting_ok=false
    elif ! cmp -s "$local_file" "$upstream_file"; then
      fail "$name" "supporting-files" "$rel_path differs from upstream and has no supporting_file_overrides entry"
      supporting_ok=false
    fi
  # find | LC_ALL=C sort is POSIX-safe; sort -z is GNU-only and fails on macOS BSD.
  # Skill filenames are well-known ASCII paths without embedded newlines, so NUL
  # separation is not needed for correctness here.
  done < <(find "$SKILLS_DIR/$name" -type f | LC_ALL=C sort)

  local listed
  while IFS= read -r listed; do
    [[ -z "$listed" || -f "$SKILLS_DIR/$name/$listed" ]] && continue
    fail "$name" "supporting-files" "override '$listed' names a file that does not exist"
    supporting_ok=false
  done < <(jq -r 'keys[]' <<<"$overrides_json")

  if [[ "$supporting_ok" == true ]]; then
    pass "$name" "supporting-files" "all supporting files ok"
  fi

  checked=$((checked + 1))
}

if [[ $# -eq 0 ]]; then
  for d in "$SKILLS_DIR"/*/; do
    check_skill "$(basename "$d")"
  done
else
  for name in "$@"; do
    check_skill "$name"
  done
fi

echo
printf 'checked: %d, errors: %d\n' "$checked" "$errors"
exit "$(( errors > 255 ? 255 : errors ))"
