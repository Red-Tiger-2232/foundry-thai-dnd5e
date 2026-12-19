"""Collect item/feature/spell/actor names for Thai hover tooltips: work/in/names_N.json.
Agents write work/out/names_N.json = {english: thai}. 2014 spell names come from data/spells.json."""
import json, pathlib, collections
root = pathlib.Path(__file__).resolve().parent.parent
sp = {v["name"]: v["th"] for v in json.loads((root / "data/spells.json").read_text(encoding="utf-8")).values() if isinstance(v, dict) and v.get("th")}
names = collections.OrderedDict()
for f in sorted(root.glob("extract/*.json")):
    for r in json.loads(f.read_text(encoding="utf-8")):
        k = r["key"].split("!")[1]
        if k not in ("items", "actors.items", "actors"): continue
        n = r["name"].strip()
        if not n or n in sp: continue
        e = names.setdefault(n, {"en": n, "type": r.get("type"), "pack": f.stem, "hint": ""})
        if not e["hint"] and k != "actors":
            d = ((r.get("system") or {}).get("description") or {}).get("value") or ""
            import re; e["hint"] = re.sub(r"<[^>]+>|@\w+\[[^\]]*\](\{[^}]*\})?|\[\[[^\]]*\]\]", " ", d)
            e["hint"] = " ".join(e["hint"].split())[:160]
items = sorted(names.values(), key=lambda e: (e["type"] or "", e["en"]))
n = 6; size = -(-len(items) // n)
for i in range(n):
    (root / f"work/in/names_{i+1}.json").write_text(json.dumps(items[i*size:(i+1)*size], ensure_ascii=False, indent=1), encoding="utf-8")
(root / "work/out/names_spells.json").write_text(json.dumps(sp, ensure_ascii=False, indent=1), encoding="utf-8")
print("names", len(items), "batches", n, "prefilled spells", len(sp))
