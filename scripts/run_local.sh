#!/bin/zsh
# launchd entry: 02:00 Asia/Taipei. CLI-only, never opens a browser.
# Push to origin only when ROUTER_PUSH=1 (set in launchd plist when approved).
# This job is the single daily publisher for faq.com.tw (agreed with 4090 w9:p1, 2026-11-18).
# It syncs with origin/master before running and again right before pushing, builds the exact
# commit it pushes, and never force-pushes. Any failed step stops publishing (non-zero rc).
set -u
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/Applications/Codex.app/Contents/Resources:$HOME/.nvm/versions/node/v22.23.1/bin:/usr/bin:/bin"
export BROWSER=none
cd "$HOME/Projects/synapse-news" || exit 1
mkdir -p logs; LOG="logs/run-$(date +%Y%m%d-%H%M).log"
exec >>"$LOG" 2>&1
echo "== start $(date)"; BR=auto/local-pipeline
GIT_ID=(-c user.name="Archie" -c user.email="41898282+Archie0125@users.noreply.github.com")
notify() { osascript -e "display notification \"$1, see $LOG\" with title \"synapse-news\"" 2>/dev/null; }
finish() { [ "$1" -ne 0 ] && notify "FAQ daily update failed rc=$1"; echo "== end $(date) rc=$1"; exit "$1"; }

# Tracked files must be clean and no merge may be in progress (untracked files are allowed).
require_clean() {
  if [ -e "$(git rev-parse --git-path MERGE_HEAD)" ] || ! git diff --quiet || ! git diff --staged --quiet; then
    echo "ERROR: worktree not clean before $1 (tracked changes or merge in progress); nothing pushed"
    git status --short | head -20
    return 1
  fi
}

# Merge the latest origin/master into the work branch. Returns 1 (leaving no half-merge) on any failure.
sync_master() {
  require_clean "sync" || return 1
  if ! git fetch -q origin master; then echo "ERROR: git fetch origin master failed"; return 1; fi
  if ! git "${GIT_ID[@]}" merge -q --no-edit origin/master; then
    git merge --abort 2>/dev/null
    echo "ERROR: merge of origin/master into $BR failed; aborted, nothing pushed"
    [ -e "$(git rev-parse --git-path MERGE_HEAD)" ] && echo "ERROR: merge abort did not clean up"
    return 1
  fi
  echo "synced with origin/master ($(git rev-parse --short origin/master))"
}

# Build exactly one commit in a throwaway clean worktree, so untracked local files (e.g. src/data/threads-queue.json)
# cannot make the check differ from what Vercel builds from the pushed commit.
build_commit() {
  local sha=$1 wt rc
  wt=$(mktemp -d "${TMPDIR:-/tmp}/faq-build.XXXXXX") || return 1
  echo "== building $(git rev-parse --short "$sha") in clean worktree $wt"
  git worktree add -q --detach "$wt/src" "$sha" || { rm -rf "$wt"; return 1; }
  (cd "$wt/src" && npm ci --legacy-peer-deps && npx astro build); rc=$?
  git worktree remove --force "$wt/src" 2>/dev/null; rm -rf "$wt"
  return $rc
}

# Never create the branch implicitly: a branch cut from an arbitrary HEAD could publish unrelated commits.
git checkout --no-guess -q "$BR" 2>/dev/null
if [ "$(git symbolic-ref --short HEAD 2>/dev/null)" != "$BR" ]; then
  echo "ERROR: could not switch to existing branch $BR"; finish 7
fi
sync_master || finish 6
# Only files the pipeline writes this run may be committed: refuse leftovers in the publish paths.
LEFTOVER=$(git ls-files --others --exclude-standard -- data/ src/content/articles/)
if [ -n "$LEFTOVER" ]; then
  echo "ERROR: untracked leftovers in publish paths before the pipeline ran; nothing pushed:"; print -r -- "$LEFTOVER" | head -20
  finish 9
fi

.venv/bin/python scripts/run_local.py "$@"; RC=$?
echo "== pipeline rc=$RC"
[ $RC -eq 0 ] || finish $RC

if ! git add data/ src/content/articles/; then echo "ERROR: git add failed"; finish 8; fi
if ! git diff --staged --quiet; then
  if ! git "${GIT_ID[@]}" commit -q -m "chore: local pipeline run $(date +%Y-%m-%d_%H%M)"; then
    echo "ERROR: commit failed; nothing pushed"; finish 8
  fi
  echo "committed $(git rev-parse --short HEAD) on $BR (built before push)"
else
  echo "no new articles"
fi

# Publish anything on the work branch that master does not have yet (today's commit or an earlier unpushed one).
if [ "${ROUTER_PUSH:-0}" != "1" ]; then echo "push disabled (ROUTER_PUSH!=1)"; finish 0; fi
sync_master || finish 6
if [ "$(git rev-list --count origin/master..HEAD)" -eq 0 ]; then
  echo "nothing to push (master already has everything)"; finish 0
fi
HEAD_TO_PUSH=$(git rev-parse HEAD)
build_commit "$HEAD_TO_PUSH" || { echo "ERROR: build of $HEAD_TO_PUSH failed; nothing pushed"; finish 4; }
if git push origin "${HEAD_TO_PUSH}:refs/heads/master"; then
  echo "pushed to origin/master ($(git rev-parse --short "$HEAD_TO_PUSH"))"
  finish 0
fi
echo "ERROR: push to origin/master failed"; finish 5
