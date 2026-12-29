#!/bin/sh
set -eu
cd -P "$(dirname "$0")"
if ! command -v python3 >/dev/null 2>&1; then
  echo 'Install Python 3.12 with venv and pip, then run this script again.' >&2
  exit 1
fi
exec python3 launch.py "$@"
