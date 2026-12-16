#!/usr/bin/env bash
# Publish a directory to a branch of its own as a snapshot commit, if anything changed.
#
#   publish-data.sh DIR [BRANCH]          BRANCH defaults to "data"
#
# DIR's contents are laid over the branch's root, so files already on the branch
# that DIR does not mention stay. The branch holds only what is published to it,
# so it never touches main or triggers a Pages deploy, and its history is a
# record of the files over time. PUBLISH_REMOTE overrides the remote (used to
# test this against a local bare repository); otherwise it is this repository,
# authenticated with GITHUB_TOKEN.
set -euo pipefail

dir=$1
branch=${2:-data}
remote=${PUBLISH_REMOTE:-"https://x-access-token:${GITHUB_TOKEN:?GITHUB_TOKEN is not set}@github.com/${GITHUB_REPOSITORY:?GITHUB_REPOSITORY is not set}.git"}
dir=$(cd "$dir" && pwd)

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
git -C "$work" init -q -b "$branch"
git -C "$work" remote add origin "$remote"
# Continue from the branch if it exists; otherwise this is its first commit.
if git -C "$work" fetch -q --depth=1 origin "$branch" 2>/dev/null; then
  git -C "$work" reset -q --hard FETCH_HEAD
fi

cp -R "$dir"/. "$work"/
cd "$work"
git add -A
if git diff --cached --quiet; then
  echo "Nothing changed."
  exit 0
fi
git -c user.name="github-actions[bot]" \
    -c user.email="41898282+github-actions[bot]@users.noreply.github.com" \
    commit -q -m "Resort reports $(date -u +%Y-%m-%dT%H:%MZ)"
git push -q origin "$branch"
echo "Published $(git diff-tree --root --no-commit-id --name-only -r HEAD | wc -l | tr -d ' ') changed file(s) to $branch."
