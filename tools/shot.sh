#!/bin/zsh
# 사용: tools/shot.sh <출력 폴더> "<장> [기다림...]" ...   (로컬 서버 python3 serve.py 가 떠 있어야 함)
#   예: tools/shot.sh /tmp/out "7 800 800 800"     PAGE=?notes=1 VW=1440 VH=900 tools/shot.sh /tmp/out "9 600"
DIR="${0:A:h}"; OUT=$1; shift; mkdir -p "$OUT"
PORT=$(( 9400 + RANDOM % 500 )); PROF=$(mktemp -d)
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --hide-scrollbars --remote-debugging-port=$PORT --user-data-dir=$PROF --autoplay-policy=no-user-gesture-required about:blank >/dev/null 2>&1 &
CPID=$!
for i in {1..30}; do WS=$(curl -s localhost:$PORT/json | python3 -c "import json,sys; print([t for t in json.load(sys.stdin) if t['type']=='page'][0]['webSocketDebuggerUrl'])" 2>/dev/null) && [ -n "$WS" ] && break; /bin/sleep 0.5; done
for spec in "$@"; do
  set -- ${=spec}; n=$1; shift
  node "$DIR/shot.mjs" "$WS" "$OUT/s$n" "http://127.0.0.1:8000/${PAGE:-}#$n" "$@"
done
kill $CPID; /bin/sleep 0.3; rm -rf $PROF 2>/dev/null
