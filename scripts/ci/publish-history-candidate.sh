#!/usr/bin/env bash
# Copyright (c) 2026 Bereket Abera
# SPDX-License-Identifier: AGPL-3.0-only
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
[[ "${GITHUB_REPOSITORY:-}" == BereketAbera/plane-platform ]]
[[ "${GITHUB_REF:-}" == refs/heads/codex/vps-coolify-migrations-20261211 ]]
[[ "${PLATFORM:-}" == linux/amd64 ]]
revision="$(git rev-parse HEAD)"
[[ "$revision" == "${GITHUB_SHA:?}" ]]
[[ -z "$(git status --porcelain)" ]]
apps/wayline/scripts/publish-gate.sh ghcr.io/bereketabera/wayline

work="$(mktemp -d)"
registry="wayline-history-staging-${GITHUB_RUN_ID:?}"
cleanup() {
  docker rm -f "$registry" >/dev/null 2>&1 || true
  rm -rf "$work"
}
trap cleanup EXIT
mkdir "$work/context"
cp apps/wayline/backend/install_page_history.py apps/wayline/backend/check_page_history.py "$work/context/"
cp apps/wayline/backend/runtime/page_version_task.py "$work/context/"
cp apps/wayline/MODIFICATIONS.md "$work/context/"
cp apps/wayline/runtime/Dockerfile.backend-history-fix "$work/context/Dockerfile"
tag="history-${revision:0:12}"
staging="localhost:5059/wayline/backend"
destination="ghcr.io/bereketabera/wayline/backend"
docker run -d --rm --name "$registry" --tmpfs /var/lib/registry:size=2g \
  --publish 127.0.0.1:5059:5000 \
  ghcr.io/distribution/distribution:3.1.2@sha256:d106962e6fe3fa69c178cec77eeeee5edb626b8df6535b7bd6b95e658a0a5ca9 >/dev/null
ready=no
for attempt in {1..30}; do
  if curl --fail --silent --max-time 2 http://127.0.0.1:5059/v2/ >/dev/null; then
    ready=yes
    break
  fi
  sleep 1
done
[[ "$ready" == yes ]]
docker buildx build --platform "$PLATFORM" --network none --provenance=false --sbom=false \
  --build-arg "WAYLINE_SOURCE_REF=$revision" \
  --output type=image,push=true,store=false --metadata-file "$work/build.json" \
  --tag "$staging:$tag" "$work/context"
digest="$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["containerimage.digest"])' "$work/build.json")"
[[ "$digest" =~ ^sha256:[0-9a-f]{64}$ ]]
python3 -B apps/wayline/checks/layer-check.py --platform "$PLATFORM" "$staging@$digest"
python3 -B apps/wayline/checks/flatten-config.py --platform "$PLATFORM" "$staging@$digest"
docker buildx imagetools create --prefer-index=false --tag "$destination:$tag" "$staging@$digest"
docker buildx imagetools inspect "$destination@$digest" >/dev/null
python3 -B apps/wayline/checks/layer-check.py --platform "$PLATFORM" "$destination@$digest"
printf 'WAYLINE_HISTORY_CANDIDATE=%s@%s\nSOURCE_REVISION=%s\n' "$destination" "$digest" "$revision"
{
  printf 'Wayline history candidate: `%s@%s`\n\n' "$destination" "$digest"
  printf 'Source revision: `%s`\n\nNo production tag, branch, route or workload was changed.\n' "$revision"
} >>"${GITHUB_STEP_SUMMARY:?}"
