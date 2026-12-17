"""Collect projects/*/meta.json into projects.json for the homepage."""
import json, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
items = []
for m in sorted(root.glob("projects/*/meta.json")):
    d = json.loads(m.read_text())
    d["thumb"] = f"assets/thumbs/{d['slug']}.webp"
    items.append(d)
items.sort(key=lambda d: d["order"])
(root / "projects.json").write_text(json.dumps(items, indent=1, ensure_ascii=False))
print(f"{len(items)} projects")
