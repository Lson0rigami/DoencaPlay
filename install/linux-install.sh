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
versionfile="$stage/.doencaplay-version"
"$stage/Doencaplay" --version-file "$versionfile"
version="$(cat "$versionfile")"
[[ "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+([a-z]+[0-9]+)?$ ]] || { echo 'Não foi possível confirmar a versão do pacote.'; exit 1; }
if [[ "$stage" == *\"* || "$stage" == *\\* || "$stage" == *%* || "$stage" == *$'\n'* ]]; then
  echo "Caminho incompatível com o atalho desktop."
  exit 1
fi
# Keep prior versions; use a single stable entry point for updated shortcuts.
[[ ! -e "$base/current" || -L "$base/current" ]] || { echo 'Caminho current ocupado.'; exit 1; }
link="$base/.current-${stage##*/}"
ln -s "$stage" "$link"
mv -Tf -- "$link" "$base/current"
# The current symlink now references the new immutable build.
trap - EXIT
desktop="$(mktemp "$HOME/.local/share/applications/doencaplay.XXXXXXXX")"
printf '[Desktop Entry]\nType=Application\nName=Doencaplay\nExec="%s/Doencaplay"\nTerminal=false\nCategories=Game;\n' "$base/current" > "$desktop"
mv -f -- "$desktop" "$HOME/.local/share/applications/doencaplay.desktop"
trap - EXIT
echo "Doencaplay $version instalado. Abra pelo menu de aplicativos."
echo "Atalho atualizado: $base/current/Doencaplay"
echo "Executável: $stage/Doencaplay"
