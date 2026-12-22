#!/bin/bash
# Publish the built site to the gh-pages branch (GitHub Pages serves zantebeauty.co.za from it).
#
#   python3 tools/build.py              # build the pages first
#   bash tools/deploy.sh "what changed"
#
# Optional: DEPLOY_TRAILER="Co-Authored-By: ..." adds lines at the end of the deploy commit message.
# The gh-pages copy lives in a git worktree next to this repo (../zh-pages), made on first use.
set -e
SRC="$(cd "$(dirname "$0")/.." && pwd)"
DEST="${DEPLOY_DIR:-$SRC/../zh-pages}"

git -C "$SRC" fetch -q origin gh-pages
if [ ! -e "$DEST/.git" ]; then
  git -C "$SRC" worktree add -q --detach "$DEST" origin/gh-pages
fi
cd "$DEST"
git fetch -q origin gh-pages
git checkout -q --detach origin/gh-pages
git reset -q --hard origin/gh-pages

# what the live site needs: pages, domain, search files and every asset
cp "$SRC"/*.html .
cp "$SRC"/CNAME "$SRC"/robots.txt "$SRC"/sitemap.xml .
mkdir -p assets
cp -r "$SRC"/assets/. assets/

git add -A
if git diff --cached --quiet; then echo "nothing to deploy"; exit 0; fi
git commit -q -m "Deploy: ${1:-site update}" ${DEPLOY_TRAILER:+-m "$DEPLOY_TRAILER"}
for i in 1 2 3 4; do
  if git push -q origin HEAD:gh-pages; then echo "deployed $(git log --oneline -1)"; exit 0; fi
  sleep $((2 ** i))
done
echo "push failed"; exit 1
