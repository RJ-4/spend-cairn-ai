#!/usr/bin/env bash
# Tests next_version.sh. CI runs it on every push.
#
# Parameters: none.
# Returns: exit status 0 when every case gives the expected answer.
# Fails: exit status 1 when a case does not.
set -euo pipefail

cd "$(dirname "$0")"
failed=0

# Runs the script for one case, and reports a wrong answer.
# Parameters: what is checked, the kind of release, the tags separated by spaces, and the
# expected answer, which is "refused" when the script must fail.
# Returns: 0. Fails: never, a wrong answer is only counted.
expect() {
  local found
  found=$(tr ' ' '\n' <<<"$3" | bash next_version.sh "$2" 2>/dev/null) || found="refused"
  if [[ $found != "$4" ]]; then
    echo "FAIL $1: expected $4, found $found"
    failed=$((failed + 1))
  fi
}

expect "the first patch release" patch "" 0.1.0
expect "the first major release" major "" 0.1.0
expect "a patch" patch "v1.2.3" 1.2.4
expect "a minor change" minor "v1.2.3" 1.3.0
expect "a major change" major "v1.2.3" 2.0.0
expect "10 is above 9" patch "v1.10.0 v1.9.5" 1.10.1
expect "the highest tag, not the last" patch "v2.0.0 v1.9.9" 2.0.1
expect "other tags are ignored" patch "v9.0.0-rc1 v9.0 9.0.0 latest v1.2.3" 1.2.4
expect "an unknown kind" huge "v1.2.3" refused
expect "no kind" "" "v1.2.3" refused

if ((failed > 0)); then
  echo "$failed cases failed"
  exit 1
fi
echo "All cases passed"
