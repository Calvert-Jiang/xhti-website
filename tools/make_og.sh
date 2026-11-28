#!/bin/zsh
# 用本机 Chrome 无头模式把 tools/og.html 截成 site/og.png（1200×630）喵～
set -e
cd "$(dirname "$0")/.."
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --hide-scrollbars \
  --force-device-scale-factor=1 --window-size=1200,630 --screenshot="$PWD/site/og.png" "file://$PWD/tools/og.html" 2>/dev/null
sips -g pixelWidth -g pixelHeight site/og.png | tail -2
