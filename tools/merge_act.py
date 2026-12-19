"""Merge work/out/act_*.json and flav_*.json into data/activities.json."""
import json, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
out = {"names": {}, "flavors": {}}
for f in sorted((root / "work/out").glob("act_*.json")):
    # Buttons show Thai only (players who cannot read English); the agents' "ไทย (English)" keeps the source handy for review.
    for k, v in json.loads(f.read_text(encoding="utf-8")).items():
        if v != k: out["names"][k] = v[: -len(k) - 3].strip() if v.endswith(f" ({k})") else v
for f in sorted((root / "work/out").glob("flav_*.json")):
    out["flavors"].update(json.loads(f.read_text(encoding="utf-8")))
(root / "data/activities.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("names", len(out["names"]), "flavors", len(out["flavors"]))
