#!/bin/sh
# Start a headless Chrome with a debug port for checks/cdp.mjs (if not running).
# Then from the project root:
#   export PATH="$PWD/tools/node/bin:$PATH"
#   node web/hero_aura/checks/cdp.mjs "http://127.0.0.1:8765/web/hero_aura/?t=1.2" still.png 1440 900 2500
# Needs a local server: python3 -m http.server 8765 --bind 127.0.0.1
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
if ! curl -s --max-time 1 http://127.0.0.1:9333/json/version >/dev/null; then
  "$CHROME" --headless=new --remote-debugging-port=9333 --user-data-dir=/tmp/aura-profile \
    --no-first-run --hide-scrollbars about:blank >/dev/null 2>&1 &
  sleep 2
fi
echo "chrome ready on 9333"
