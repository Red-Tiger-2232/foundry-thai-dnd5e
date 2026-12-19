"""Collect untranslated English descriptions of a group of packs into work/in/<group>_N.json.
Usage: python tools/make_text_batches.py <group> <targetCharsPerBatch>"""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from texthash import text_hash, norm
root = pathlib.Path(__file__).resolve().parent.parent
GROUPS = {
  "char": ["classes", "subclasses", "classfeatures", "races", "backgrounds", "classes24", "origins24", "feats24", "heroes"],
  "spells24": ["spells24"],
  "items": ["items", "equipment24", "tradegoods"],
  "monsters": ["monsterfeatures", "monsterfeatures24", "monsters", "actors24"],
  "rules": ["content24", "rules"],  # rule pages: the hover tooltips for skills, abilities, glossary terms
}
conditions = set(json.loads((root / "data/conditions.json").read_text(encoding="utf-8")))
group, target = sys.argv[1], int(sys.argv[2])
done = set()
tp = root / "data/texts.json"
if tp.exists(): done = set(json.loads(tp.read_text(encoding="utf-8")))
for e in json.loads((root / "extract/spells.json").read_text(encoding="utf-8")):
    v = (e.get("system", {}).get("description") or {}).get("value")
    if v: done.add(text_hash(norm(v)))  # 2014 spells handled by data/spells.json
for f in (root / "work/in").glob("*_*.json"):  # already batched (any group)
    if not f.name.startswith("batch_"):
        done |= {x["key"] for x in json.loads(f.read_text(encoding="utf-8"))}
from spellfacts import facts
entries = {}
for p in GROUPS[group]:
    for r in json.loads((root / f"extract/{p}.json").read_text(encoding="utf-8")):
        kind = r["key"].split("!")[1]
        if kind == "journal.pages":
            if group != "rules" or r["type"] != "rule" or r["_id"] in conditions: continue
            v = (r.get("text") or {}).get("content") or ""
        elif kind not in ("items", "actors.items"): continue
        else: v = (r.get("system", {}).get("description") or {}).get("value") or ""
        if not v.strip(): continue
        h = text_hash(norm(v))
        if h in done or h in entries: continue
        e = {"key": h, "name": r["name"], "type": r["type"], "pack": p, "desc": norm(v)}
        if r["type"] == "spell": e["facts"] = facts(r["system"])
        entries[h] = e
items = sorted(entries.values(), key=lambda e: (e["pack"], e["name"]))
batches, cur, size = [], [], 0
for e in items:
    cur.append(e); size += len(e["desc"])
    if size >= target: batches.append(cur); cur, size = [], 0
if cur: batches.append(cur)
for i, b in enumerate(batches, 1):
    (root / f"work/in/{group}_{i}.json").write_text(json.dumps(b, ensure_ascii=False, indent=1), encoding="utf-8")
print(group, "entries", len(items), "batches", len(batches), [sum(len(e["desc"]) for e in b) for b in batches])
