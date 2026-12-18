"""Collect projects/*/meta.json into projects.json for the homepage."""
import json, pathlib, subprocess
from datetime import datetime, timezone
root = pathlib.Path(__file__).resolve().parent.parent


def first_added(meta):
    """When the project's meta.json first entered git (UTC ISO), or now for a project not yet committed."""
    try:
        out = subprocess.run(["git", "log", "--diff-filter=A", "--follow", "--format=%aI", "--", str(meta)],
                             cwd=root, capture_output=True, text=True, check=True).stdout.split()
        if out:
            return datetime.fromisoformat(out[-1]).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    except (OSError, subprocess.CalledProcessError):
        pass
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


items = []
for m in sorted(root.glob("projects/*/meta.json")):
    d = json.loads(m.read_text())
    if not d.get("added"):  # publish date for "Newest" sorting on the homepage; set once, then kept
        d["added"] = first_added(m)
        m.write_text(json.dumps(d, indent=2, ensure_ascii=False))
    d["thumb"] = f"assets/thumbs/{d['slug']}.webp"
    items.append(d)
RANK = {"Danish Christmas": 0, "Finance": 1, "Free choice": 2}
items.sort(key=lambda d: (RANK.get(d["category"], 9), d["order"]))
for i, d in enumerate(items, 1):  # renumber: Christmas first, new projects (order 99) at the end of their group
    if d["order"] != i:
        d["order"] = i
        mp = root / "projects" / d["slug"] / "meta.json"
        m = json.loads(mp.read_text()); m["order"] = i
        mp.write_text(json.dumps(m, indent=2, ensure_ascii=False))
(root / "projects.json").write_text(json.dumps(items, indent=1, ensure_ascii=False))
print(f"{len(items)} projects")

# Regenerate the README project table
readme = root / "README.md"
txt = readme.read_text()
start, end = "| # | Project | Theme | Data |", "\n## How it works"
rows = [start, "|---|---------|-------|------|"] + [
    f"| {p['order']} | [{p['title']}](projects/{p['slug']}/) | {p['category']} | {p['data']} |" for p in items]
if start in txt:
    txt = txt[: txt.index(start)] + "\n".join(rows) + "\n" + txt[txt.index(end):]
    readme.write_text(txt)
