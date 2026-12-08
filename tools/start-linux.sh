#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if ! python -c 'import tkinter' 2>/dev/null; then
  echo 'Instale Python e Tk pelo gerenciador de pacotes (Arch: python tk).' >&2
  exit 1
fi
# No system modification, package installation or privileges.
exec python -m doencaplay "$@"
