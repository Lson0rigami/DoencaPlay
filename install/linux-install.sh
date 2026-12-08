#!/usr/bin/env bash
set -euo pipefail
src="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
[[ -f "$src/Doencaplay" && -d "$src/_internal" ]] || { echo "Extraia o ZIP completo antes de instalar."; exit 1; }
base="$HOME/.local/share/Doencaplay"
mkdir -p "$base/releases" "$HOME/.local/share/applications"
stage="$(mktemp -d "$base/releases/build.XXXXXXXX")"
trap 'rm -rf -- "$stage"' EXIT
cp -a -- "$src/." "$stage/"
chmod u+x "$stage/Doencaplay"
if [[ "$stage" == *\"* || "$stage" == *\\* || "$stage" == *%* || "$stage" == *$'\n'* ]]; then
  echo "Caminho incompatível com o atalho desktop."
  exit 1
fi
# Keep prior versions; never replace a running executable or user configuration.
desktop="$(mktemp "$HOME/.local/share/applications/doencaplay.XXXXXXXX")"
printf '[Desktop Entry]\nType=Application\nName=Doencaplay\nExec="%s/Doencaplay"\nTerminal=false\nCategories=Game;\n' "$stage" > "$desktop"
mv -f -- "$desktop" "$HOME/.local/share/applications/doencaplay.desktop"
trap - EXIT
echo "Instalado. Abra Doencaplay no menu de aplicativos."
echo "Executável: $stage/Doencaplay"
