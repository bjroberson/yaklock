#!/usr/bin/env bash
set -euo pipefail
repo="repos/$GITHUB_REPOSITORY"
version=${TAG#v}
deb="yaklock_${version}-1_all.deb"
arch="yaklock-${version}-1-any.pkg.tar.zst"
test -s "docs/$TAG.md"
gh run download "$GITHUB_RUN_ID" -n "verified-$GITHUB_SHA" -D bundle
(cd bundle && sha256sum "$deb" "$arch" | cmp - SHA256SUMS)

# Never move a tag or replace assets. A failed staging attempt needs inspection.
if gh release view "$TAG" >/dev/null 2>&1; then
    echo "Release or draft $TAG already exists. Leaving it untouched."
    exit 0
fi
gh api "$repo/git/refs" -f ref="refs/tags/$TAG" -f sha="$GITHUB_SHA" --silent
check_tag() {
    test "$(gh api "$repo/git/ref/tags/$TAG" --jq .object.sha)" = "$GITHUB_SHA"
}
check_tag
gh release create "$TAG" --draft --verify-tag --target "$GITHUB_SHA" \
    --title "YaKlock $TAG" --notes-file "docs/$TAG.md" \
    "bundle/$deb" "bundle/$arch" bundle/SHA256SUMS
id=$(gh release view "$TAG" --json databaseId --jq .databaseId)
verify_assets() {
    local dir
    dir=$(mktemp -d)
    gh api "$repo/releases/$id/assets" > "$dir/assets.json"
    jq -e 'length == 3' "$dir/assets.json"
    for name in SHA256SUMS "$deb" "$arch"; do
        asset=$(jq -er --arg name "$name" '.[] | select(.name == $name and .state == "uploaded") | .id' "$dir/assets.json")
        gh api -H 'Accept: application/octet-stream' "$repo/releases/assets/$asset" > "$dir/$name"
    done
    cmp bundle/SHA256SUMS "$dir/SHA256SUMS"
    (cd "$dir" && sha256sum --strict --check SHA256SUMS)
    check_tag
}
verify_assets
gh api --method PATCH "$repo/releases/$id" -F draft=false -f make_latest=true --silent
test "$(gh api "$repo/releases/tags/$TAG" --jq .id)" = "$id"
verify_assets
