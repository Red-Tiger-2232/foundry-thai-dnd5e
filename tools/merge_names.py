"""Merge work/out/names_*.json (+ 2014 spell names) into data/names.json. data/terms.json wins where both define a word."""
import json, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
names = {}
for f in sorted((root / "work/out").glob("names_*.json")):
    names.update(json.loads(f.read_text(encoding="utf-8")))
terms = json.loads((root / "data/terms.json").read_text(encoding="utf-8")); terms.pop("_note", None)
for k, v in terms.items():
    if k in names: names[k] = v
(root / "data/names.json").write_text(json.dumps(names, ensure_ascii=False, indent=1), encoding="utf-8")
print("names", len(names))
