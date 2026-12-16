#!/usr/bin/env bash
# Publish one file to a branch of its own as a snapshot commit, if it changed.
#
#   publish-data.sh FILE [BRANCH]          BRANCH defaults to "data"
#
# The branch holds only that file, so it never touches main or triggers a Pages
# deploy, and its history is a record of the file over time. PUBLISH_REMOTE
# overrides the remote (used to test this against a local bare repository);
# otherwise it is this repository, authenticated with GITHUB_TOKEN.
set -euo pipefail

file=$1
branch=${2:-data}
remote=${PUBLISH_REMOTE:-"https://x-access-token:${GITHUB_TOKEN:?GITHUB_TOKEN is not set}@github.com/${GITHUB_REPOSITORY:?GITHUB_REPOSITORY is not set}.git"}
name=$(basename "$file")

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
git -C "$work" init -q -b "$branch"
git -C "$work" remote add origin "$remote"
# Continue from the branch if it exists; otherwise this is its first commit.
if git -C "$work" fetch -q --depth=1 origin "$branch" 2>/dev/null; then
  git -C "$work" reset -q --hard FETCH_HEAD
fi

cp "$file" "$work/$name"
cd "$work"
git add "$name"
if git diff --cached --quiet; then
  echo "$name is unchanged."
  exit 0
fi
git -c user.name="github-actions[bot]" \
    -c user.email="41898282+github-actions[bot]@users.noreply.github.com" \
    commit -q -m "Resort reports $(date -u +%Y-%m-%dT%H:%MZ)"
git push -q origin "$branch"
echo "Published $name to $branch."
