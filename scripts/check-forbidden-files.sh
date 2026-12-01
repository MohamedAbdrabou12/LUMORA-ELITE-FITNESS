#!/usr/bin/env bash
# Fails if tracked files include things that must never be in this public repo.
# Run locally before committing:  bash scripts/check-forbidden-files.sh
set -euo pipefail
export LC_ALL=C.UTF-8

cd "$(git rev-parse --show-toplevel)"

patterns=(
  '(^|/)\.env$'
  '(^|/)\.env\.(?!example$)[^/]+$'
  '\.(pem|key|p12|pfx|keystore)$'
  '(^|/)id_(rsa|ed25519)'
  '\.(zip|rar|7z|tar|tar\.gz|dump|backup|sqlite3?|db)$'
  '^reference/(?!README\.md$)'
  '^assets/(private|originals|customers)/'
  '^frontend/public/media/transformations/'   # client photos: private storage only (ADR-002)
  '^media/exports/'
  '^frontend/public/media/video/'            # video built from client photos (ADR-002)
  '(^|/)credentials[^/]*\.json$'
  '(^|/)service-account[^/]*\.json$'
)

status=0
files="$(git ls-files)"
for p in "${patterns[@]}"; do
  if matches="$(printf '%s\n' "$files" | grep -P -- "$p")"; then
    echo "::error::Forbidden file(s) tracked (pattern: $p):"
    printf '  %s\n' "$matches"
    status=1
  fi
done

if [ "$status" -eq 0 ]; then
  echo "OK: no forbidden files tracked."
fi
exit "$status"
