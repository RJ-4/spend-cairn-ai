#!/usr/bin/env bash
# Prints the number of the next release, worked out from the Git tags (decision 0003 in
# spend-cairn):
#
#   git tag --list | bash .github/scripts/next_version.sh patch
set -euo pipefail

# Prints the version after the highest released one, or 0.1.0 before the first release.
# A release tag looks like v1.2.3. Other tags are ignored.
# Parameters: the kind of release, which is patch, minor or major. The Git tags come on
# standard input, one on each line.
# Returns: 0, with the version, without the "v", on standard output.
# Fails: with 1 when the kind is not one of the three.
next_version() {
  local kind=$1
  case $kind in
    patch | minor | major) ;;
    *)
      echo "The kind of release must be patch, minor or major." >&2
      return 1
      ;;
  esac

  local latest
  latest=$(grep -E '^v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$' | sort -V | tail -n 1 || true)
  if [[ -z $latest ]]; then
    echo "0.1.0"
    return 0
  fi

  local major minor patch
  IFS=. read -r major minor patch <<<"${latest#v}"
  case $kind in
    major) echo "$((major + 1)).0.0" ;;
    minor) echo "$major.$((minor + 1)).0" ;;
    patch) echo "$major.$minor.$((patch + 1))" ;;
  esac
}

next_version "${1:-}"
