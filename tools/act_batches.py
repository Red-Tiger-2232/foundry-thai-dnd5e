"""Collect activity names / chat flavors that are not Thai: work/in/act_N.json, work/in/flav_1.json.
Output agents write work/out/<same>.json as {english: thai}. Build: data/activities.json via tools/merge_act.py."""
import json, pathlib, collections, re
root = pathlib.Path(__file__).resolve().parent.parent
TH = re.compile("[\u0E00-\u0E7F]")
names = collections.OrderedDict(); flav = collections.OrderedDict()
for f in sorted(root.glob("extract/*.json")):
    for r in json.loads(f.read_text(encoding="utf-8")):
        acts = (r.get("system") or {}).get("activities") or {}
        if not isinstance(acts, dict): continue
        for a in acts.values():
            n = (a.get("name") or "").strip()
            if n and not TH.search(n):
                e = names.setdefault(n, {"en": n, "types": [], "items": [], "pack": f.stem})
                if a.get("type") not in e["types"]: e["types"].append(a.get("type"))
                if len(e["items"]) < 4 and r["name"] not in e["items"]: e["items"].append(r["name"])
            cf = ((a.get("description") or {}).get("chatFlavor") or "").strip()
            if cf and not TH.search(cf):
                e = flav.setdefault(cf, {"en": cf, "items": []})
                if len(e["items"]) < 3 and r["name"] not in e["items"]: e["items"].append(r["name"])
items = sorted(names.values(), key=lambda e: (e["pack"], e["items"][0]))
n = 4; size = -(-len(items) // n)
for i in range(n):
    (root / f"work/in/act_{i+1}.json").write_text(json.dumps(items[i*size:(i+1)*size], ensure_ascii=False, indent=1), encoding="utf-8")
(root / "work/in/flav_1.json").write_text(json.dumps(list(flav.values()), ensure_ascii=False, indent=1), encoding="utf-8")
sp = json.loads((root / "data/spells.json").read_text(encoding="utf-8"))
(root / "work/spellnames.tsv").write_text("\n".join(f"{v['name']}\t{v['th']}" for v in sp.values() if isinstance(v, dict) and v.get("th")), encoding="utf-8")
print("names", len(items), "batches", n, "flavors", len(flav))
