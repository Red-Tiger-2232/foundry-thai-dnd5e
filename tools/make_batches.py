"""Split untranslated SRD 2014 spells into balanced batch files work/in/batch_N.json."""
import json, pathlib, re, sys
root = pathlib.Path(__file__).resolve().parent.parent
N = int(sys.argv[1]) if len(sys.argv) > 1 else 6
src = json.loads((root / "extract/spells.json").read_text(encoding="utf-8"))
done = json.loads((root / "data/spells.json").read_text(encoding="utf-8"))

def facts(sy):
    f = {"level": sy["level"], "school": sy["school"],
         "duration": f'{sy["duration"].get("value","")} {sy["duration"]["units"]}'.strip(),
         "range": f'{sy["range"].get("value","") or ""} {sy["range"]["units"]}'.strip(),
         "properties": sy.get("properties", [])}
    t = sy.get("target", {}).get("template", {})
    if t.get("type"): f["area"] = f'{t.get("size")} ft {t["type"]}'
    if sy.get("materials", {}).get("value"): f["materials"] = sy["materials"]["value"]
    acts = []
    for a in sy.get("activities", {}).values():
        d = {"type": a["type"], "name": a.get("name", "")}
        if a.get("attack"): d["attack"] = a["attack"].get("type")
        if a.get("save"): d["save"] = a["save"].get("ability")
        dmg = a.get("damage", {})
        parts = dmg.get("parts") or []
        if parts:
            d["damage"] = [(p.get("custom", {}).get("formula") if p.get("custom", {}).get("enabled") else
                            f'{p.get("number") or ""}d{p.get("denomination")}{("+" + p["bonus"]) if p.get("bonus") else ""}')
                           + " " + "/".join(p.get("types", [])) for p in parts]
            if dmg.get("onSave"): d["onSave"] = dmg["onSave"]
        if a.get("healing"): d["healing"] = True
        acts.append(d)
    f["activities"] = acts
    return f

items = [r for r in src if r["key"].startswith("!items!") and r["type"] == "spell" and r["_id"] not in done]
items.sort(key=lambda r: -len(r["system"]["description"]["value"]))
batches = [[] for _ in range(N)]; sizes = [0] * N
for r in items:  # greedy balance by text length
    i = sizes.index(min(sizes))
    batches[i].append({"id": r["_id"], "name": r["name"], "identifier": r["system"]["identifier"],
                       "facts": facts(r["system"]), "desc": r["system"]["description"]["value"]})
    sizes[i] += len(r["system"]["description"]["value"])
for i, b in enumerate(batches, 1):
    b.sort(key=lambda e: e["name"])
    (root / f"work/in/batch_{i}.json").write_text(json.dumps(b, ensure_ascii=False, indent=1), encoding="utf-8")
    print(i, len(b), sizes[i - 1])
