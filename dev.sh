#!/usr/bin/env bash
#
# dev.sh — install dependencies (if needed) and launch GridPlayer from source.
#
# Usage:
#   ./dev.sh              # install deps if missing, then run
#   ./dev.sh --reinstall  # force `poetry install` before running
#   ./dev.sh <args...>    # any extra args are passed through to gridplayer
#
set -euo pipefail

cd "$(dirname "$0")"

# --- Prerequisites -----------------------------------------------------------

if ! command -v poetry >/dev/null 2>&1; then
  echo "error: 'poetry' not found. Install it: https://python-poetry.org/docs/" >&2
  exit 1
fi

# GridPlayer relies on a system VLC install (it ships python-vlc bindings but not
# the VLC libraries themselves).
case "$(uname -s)" in
  Darwin)
    if [ ! -d /Applications/VLC.app ]; then
      echo "error: VLC.app not found in /Applications. Install VLC: https://www.videolan.org/" >&2
      exit 1
    fi
    ;;
  Linux)
    if ! ldconfig -p 2>/dev/null | grep -q 'libvlc\.so'; then
      echo "warning: libvlc not found. Install VLC (e.g. 'sudo apt install vlc')." >&2
    fi
    ;;
esac

# On macOS a stale/incorrect PYTHON_VLC_LIB_PATH breaks loading of libvlc; let the
# bundled python-vlc auto-detect the system VLC install instead.
unset PYTHON_VLC_LIB_PATH PYTHON_VLC_MODULE_PATH || true

# --- Python interpreter / virtualenv -----------------------------------------

# Poetry picks a base interpreter by probing a bare `python`, which fails when
# pyenv's global is `system` (macOS has no `python` binary -> exit 127). We avoid
# that probe entirely: create an in-project .venv from an explicit Python >= 3.10
# and *activate* it, so Poetry deterministically uses .venv regardless of any
# stale/global env registration.
if [ ! -x .venv/bin/python ]; then
  find_python() {
    local c p ver
    for c in python3.12 python3.11 python3.10 python3; do
      p="$(command -v "$c" 2>/dev/null)" || continue
      ver="$("$p" -c 'import sys;print("%d.%d"%sys.version_info[:2])' 2>/dev/null)" || continue
      case "$ver" in 3.1[0-9]|3.[2-9][0-9]) echo "$p"; return 0;; esac
    done
    return 1
  }

  PYTHON_BIN="$(find_python)" || {
    echo "error: no Python >= 3.10 found on PATH (looked for python3.12/3.11/3.10/python3)." >&2
    exit 1
  }

  echo ">> Creating virtualenv (.venv) with $PYTHON_BIN..."
  "$PYTHON_BIN" -m venv .venv
fi

# Activate the venv for this script (and any child poetry/python process).
export VIRTUAL_ENV="$PWD/.venv"
export PATH="$VIRTUAL_ENV/bin:$PATH"

# --- Dependencies ------------------------------------------------------------

FORCE_INSTALL=0
if [ "${1:-}" = "--reinstall" ]; then
  FORCE_INSTALL=1
  shift
fi

# Install if forced, or if the venv isn't set up yet. We test for the installed
# console script (not `import gridplayer`, which would falsely succeed by picking
# up the source tree from the current directory).
if [ "$FORCE_INSTALL" = "1" ] || [ ! -x .venv/bin/gridplayer ]; then
  echo ">> Installing dependencies (poetry install --with dev)..."
  poetry install --with dev
fi

# --- Run ---------------------------------------------------------------------

echo ">> Launching GridPlayer..."
exec .venv/bin/gridplayer "$@"
