#!/bin/bash
# Regenerate homepage preview thumbnails. Usage: scripts/thumbs.sh [slug ...]  (server at localhost:8765)
cd "$(dirname "$0")/.."
slugs="$@"; [ -z "$slugs" ] && slugs=$(ls projects)
for s in $slugs; do
  timeout 60 google-chrome --headless=new --no-sandbox --disable-gpu --hide-scrollbars --window-size=1280,800 --virtual-time-budget=9000 --screenshot=/tmp/thumb_$s.png "http://localhost:8765/projects/$s/" >/dev/null 2>&1
  python3 -c "from PIL import Image; Image.open('/tmp/thumb_$s.png').convert('RGB').resize((640,400), Image.LANCZOS).save('assets/thumbs/$s.webp', quality=82)"
done
