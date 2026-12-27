#!/bin/zsh
# render.sh IN.html OUT.png WIDTH HEIGHT     full paths. Replaces OUT.png.
# Chrome won't open a window under 500 px. Narrow pages go in a frame of the right size, in the middle of
# a window 400 px wider, and get cropped from the centre. sips gets a crop from 0 0 wrong.
rm -f "$2"; u=$(mktemp -d); w=$3; page="file://$1"
if [ $3 -lt 500 ]; then w=$(($3 + 400)); print -r -- "<body style='margin:0'><iframe src='$page' style='position:absolute;left:200px;top:0;border:0;width:$3px;height:$4px'></iframe>" > $u/f.html; page="file://$u/f.html"; fi
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 --user-data-dir=$u/c --window-size=$w,$4 --virtual-time-budget=3000 --screenshot="$2" "$page" >/dev/null 2>&1 &
p=$!; for i in {1..40}; do sleep 0.5; [ -s "$2" ] && break; done; sleep 0.5; kill $p 2>/dev/null; rm -rf $u
[ -s "$2" ] || { echo "no picture made: $2"; exit 1 }
[ $w = $3 ] || sips -c $4 $3 "$2" >/dev/null; echo ok "$2"
