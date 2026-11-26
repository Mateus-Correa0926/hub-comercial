#!/bin/bash
# uso: render.sh arquivo.html saida.png largura altura
CH="/c/Program Files/Google/Chrome/Application/chrome.exe"
IN=$(cygpath -w "$(realpath "$1")"); OUT=$(cygpath -w "$(realpath -m "$2")")
"$CH" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 --user-data-dir="$(cygpath -w /tmp)\chrome-render" --window-size=$3,$4 --screenshot="$OUT" "file:///${IN//\//}" 2>/dev/null
ls -la "$2"
