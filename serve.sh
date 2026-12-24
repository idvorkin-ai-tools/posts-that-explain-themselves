#!/bin/sh
# Serve the site on localhost. Restart: ./serve.sh
cd "$(dirname "$0")" && P=$(cat .port) && setsid nohup python3 -m http.server "$P" --bind 127.0.0.1 --directory "$PWD/public" >/dev/null 2>&1 </dev/null &
