#!/bin/sh
# 样张截图：桌面 1440 宽、手机 390 宽
D="$(cd "$(dirname "$0")" && pwd)"
C="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
mkdir -p "$D/shots"
for f in a-journal b-brief c-timetable a2-journal-lines; do
  "$C" --headless=new --disable-gpu --hide-scrollbars --no-first-run --user-data-dir=/tmp/chrome-shot \
    --window-size=1440,${H_DESK:-3600} --screenshot="$D/shots/$f-desktop.png" "file://$D/$f.html" >/dev/null 2>&1
  "$C" --headless=new --disable-gpu --hide-scrollbars --no-first-run --user-data-dir=/tmp/chrome-shot \
    --window-size=600,1700 --screenshot="$D/shots/$f-mobile.png" "file://$D/shots/frame.html?../$f.html" >/dev/null 2>&1
done
ls -la "$D/shots"
