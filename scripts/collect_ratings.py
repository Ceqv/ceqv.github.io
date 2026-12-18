"""Snapshot every project's like and view counters into ratings.json for the homepage.

The counters live on abacus.jasoncameron.dev (namespace `ceqv-github-io`, keys `like-<slug>` and
`view-<slug>`); visitors' browsers increment them. Reading them all from each visitor's browser would
mean ~70 requests per homepage load and trip the service's rate limit (30 per 10 s), so the
`ratings` GitHub Action runs this hourly and publishes one small file on the `ratings-data` branch.

    python3 scripts/collect_ratings.py [previous_ratings.json] > ratings.json

A counter that can't be read keeps its previous value, so a flaky hour never wipes the ranking.
"""
import json, pathlib, sys, time, urllib.error, urllib.request
from datetime import datetime, timezone

API, NS = "https://abacus.jasoncameron.dev", "ceqv-github-io"
root = pathlib.Path(__file__).resolve().parent.parent


def get(key):
    """Counter value, 0 if the counter has never been hit, None if the service failed."""
    for attempt in range(3):
        try:
            with urllib.request.urlopen(f"{API}/get/{NS}/{key}", timeout=15) as r:
                return int(json.load(r).get("value", 0))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return 0
            if e.code == 429:
                time.sleep(int(e.headers.get("Retry-After", "5000")) / 1000 + 1)
                continue
        except (urllib.error.URLError, TimeoutError, ValueError):
            pass
        time.sleep(2 * (attempt + 1))
    return None


prev = {}
if len(sys.argv) > 1 and pathlib.Path(sys.argv[1]).exists():
    try:
        prev = json.loads(pathlib.Path(sys.argv[1]).read_text()).get("projects", {})
    except ValueError:
        pass

out, ok, failed = {}, 0, 0
for p in json.loads((root / "projects.json").read_text()):
    slug, row = p["slug"], {}
    for kind in ("likes", "views"):
        v = get(f"{kind[:-1]}-{slug}")
        time.sleep(0.4)  # stay well under 30 requests / 10 s
        if v is None:
            failed += 1
            if ok == 0 and failed >= 4:
                sys.exit("counter service unreachable; keeping the previous snapshot")
            v = prev.get(slug, {}).get(kind, 0)
        else:
            ok += 1
        row[kind] = v
    out[slug] = row

if ok == 0:
    sys.exit(f"counter service unreachable ({failed} failures); keeping the previous snapshot")
print(f"read {ok} counters, {failed} failed", file=sys.stderr)
json.dump({"updated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "projects": out}, sys.stdout, indent=1)
