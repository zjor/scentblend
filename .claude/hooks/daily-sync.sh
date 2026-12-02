#!/usr/bin/env bash
# SessionStart hook: once per day per clone, make sure the repo is fresh.
# - On master with a clean tree: fast-forward pull from origin.
# - Otherwise: tell Claude to warn the user and ask what to do.
# The stamp lives in .git/, so it is local to each clone and never committed.

set -u
cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0

MAIN=master
STAMP="$(git rev-parse --git-dir 2>/dev/null)/claude-daily-sync"
TODAY="$(date +%F)"

[ -f "$STAMP" ] && [ "$(cat "$STAMP")" = "$TODAY" ] && exit 0

emit() {
  # $1: message for the user, $2: context for Claude
  python3 -c 'import json,sys; print(json.dumps({"systemMessage": sys.argv[1], "hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": sys.argv[2]}}))' "$1" "$2"
}

if ! git fetch --quiet origin 2>/dev/null; then
  emit "Daily sync: git fetch failed (offline?). Will retry next session." \
       "Daily sync could not reach origin. Tell the user in one line that the repo may be out of date."
  exit 0   # no stamp, so the next session retries
fi

BRANCH="$(git symbolic-ref --short HEAD 2>/dev/null || echo DETACHED)"
DIRTY="$(git status --porcelain | wc -l | tr -d ' ')"
BEHIND="$(git rev-list --count "$MAIN..origin/$MAIN" 2>/dev/null || echo 0)"

if [ "$BRANCH" = "$MAIN" ] && [ "$DIRTY" = 0 ]; then
  if git pull --ff-only --quiet origin "$MAIN" 2>/dev/null; then
    echo "$TODAY" > "$STAMP"
    emit "Daily sync: $MAIN updated ($BEHIND new commits)." \
         "Daily sync done: $MAIN is up to date with origin ($BEHIND new commits pulled)."
  else
    emit "Daily sync: fast-forward pull of $MAIN failed." \
         "Daily sync: 'git pull --ff-only' on $MAIN failed (local $MAIN has diverged from origin). Tell the user and ask how to resolve it before other work."
  fi
  exit 0
fi

echo "$TODAY" > "$STAMP"   # warn once per day, not every session

if [ "$BRANCH" = "$MAIN" ]; then
  emit "Daily sync: $MAIN has $DIRTY uncommitted files. Not pulled." \
       "Daily sync: on $MAIN but with $DIRTY uncommitted files, so nothing was pulled. origin/$MAIN has $BEHIND new commits. Tell the user and ask one question: commit/stash and pull, move the changes to a new branch, or continue as is. Do not run git commands until the user answers."
  exit 0
fi

AHEAD="$(git rev-list --count "origin/$MAIN..HEAD" 2>/dev/null || echo 0)"
emit "Daily sync: you are on '$BRANCH', not $MAIN. Not pulled." \
     "Daily sync: first session today. The repo is NOT on $MAIN, so nothing was pulled.
- current branch: $BRANCH
- uncommitted files: $DIRTY
- commits on this branch not in origin/$MAIN: $AHEAD
- origin/$MAIN has $BEHIND commits that local $MAIN does not have
Before anything else, tell the user this in a few lines and ask one question: stay on this branch, switch to $MAIN and pull (stash or commit changes first if any), or open a pull request from this branch. Do not run git commands until the user answers."
