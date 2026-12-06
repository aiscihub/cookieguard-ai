#!/bin/sh
set -eu
# Inject the candidate into npm's test command and Node test workers. Do not use
# NODE_OPTIONS: it would also alter unrelated child CLI/Action processes.
test "${npm_lifecycle_event:-}" = test
test "${npm_lifecycle_script:-}" = 'node --test --test-timeout=30000 tests/*.test.js'
exec node --import "$COOKIEGUARD_REFRESH_PRELOAD" --test --test-timeout=30000 tests/*.test.js
