#!/bin/bash
set -eu
cd "$(dirname "$0")"
app="$HOME/.local/share/friday"
launcher="$HOME/.local/share/applications/friday.desktop"
if [[ -e "$app" || -e "$launcher" ]]; then
    echo "FRIDAY already exists. Back up and move the existing installation before installing." >&2
    exit 1
fi
mkdir -p "$app" "$(dirname "$launcher")"
install -m755 terminal.py "$app/"
install -m644 bashrc appearance.py madara.png "$app/"
template=$(<friday.desktop.in)
printf '%s\n' "${template//@APPDIR@/"$app"}" > "$launcher"
