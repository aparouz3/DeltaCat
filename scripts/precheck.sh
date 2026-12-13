#!/bin/sh
# Lightweight pre-commit checks for this fork (AGENTS.md §6.3).
# Runs on a low-memory VPS: no Gradle, no Android SDK, no Rust.
#
#   scripts/precheck.sh
#
# Checks:
#   1. every XML resource / manifest is well-formed
#   2. forbidden branding strings (app must not be called Telegram or Delta Chat)
#   3. no secrets in tracked files (keystores, tokens, private keys)
#   4. `app_name` exists in the default strings and is DeltaCat
#
# Exit code 0 = clean.

set -u

ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT" || exit 1
fail=0
note() { printf '%s\n' "$*"; }
bad() { printf 'FAIL: %s\n' "$*"; fail=1; }

note "== 1. XML well-formedness =="
if command -v xmllint >/dev/null 2>&1; then
    xml_check() { xmllint --noout "$1" 2>&1; }
else
    xml_check() { python3 -c 'import sys, xml.etree.ElementTree as ET; ET.parse(sys.argv[1])' "$1" 2>&1; }
fi
xml_files=$(find src/main/res src/main/AndroidManifest.xml -name '*.xml' -type f 2>/dev/null)
xml_count=0
for f in $xml_files; do
    xml_count=$((xml_count + 1))
    if ! out=$(xml_check "$f"); then
        bad "$f: $out"
    fi
done
note "checked $xml_count XML files"
[ -d tgui ] && note "note: tgui/ is parked; its XML is not checked"

note "== 2. Forbidden branding in the default strings =="
if grep -nE '<string name="app_name">[^<]*(Telegram|Delta ?Chat)' src/main/res/values/strings.xml; then
    bad "app_name must be DeltaCat (owner decision, see docs/STATE.md)"
fi

note "== 3. Secrets in tracked files =="
if git rev-parse --git-dir >/dev/null 2>&1; then
    # google-services.json ships with upstream Delta Chat and the api_key in it is
    # a public Android client key, not a secret. tgui/ is parked donor code.
    secrets=$(git ls-files -z | xargs -0 grep -lE '(ghp_[A-Za-z0-9]{20,}|BEGIN [A-Z ]*PRIVATE KEY|AIza[0-9A-Za-z_-]{30,})' 2>/dev/null \
        | grep -vE '^(google-services\.json|tgui/)')
    if [ -n "$secrets" ]; then
        bad "possible secrets in: $secrets"
    fi
    if git ls-files | grep -E '\.(jks|keystore)$|^local\.properties$'; then
        bad "keystore or local.properties is tracked"
    fi
fi

note "== 4. app_name =="
if ! grep -q '<string name="app_name">DeltaCat</string>' src/main/res/values/strings.xml; then
    bad 'default strings.xml must contain <string name="app_name">DeltaCat</string>'
fi

note "== 5. docs/STATE.md =="
if [ ! -f docs/STATE.md ]; then
    bad "docs/STATE.md is missing (AGENTS.md §6)"
elif grep -q 'EMPTY_STATE: yes' docs/STATE.md || grep -qE '^(Stage|Branch): *<.*>$' docs/STATE.md; then
    bad "docs/STATE.md still holds placeholder values"
fi

if [ "$fail" -ne 0 ]; then
    note "precheck: FAILED"
    exit 1
fi
note "precheck: OK"
