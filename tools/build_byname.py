"""Name index for imported copies (D&D Beyond importer, Plutonium SRD, hand-made) whose English text differs
from the SRD text: data/byname.json  {"<type>|<name>": {"2014": ref, "2024": ref}}, ref = "s:<spell id>" or "t:<text hash>".
Only names whose Thai text exists are listed."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from texthash import text_hash, norm
root = pathlib.Path(__file__).resolve().parent.parent
texts = json.loads((root / "data/texts.json").read_text(encoding="utf-8"))
spells = json.loads((root / "data/spells.json").read_text(encoding="utf-8"))
PACKS = {"2014": ["items", "classfeatures", "races", "subclasses", "backgrounds", "spells", "monsterfeatures"],
         "2024": ["equipment24", "classes24", "feats24", "origins24", "spells24", "monsterfeatures24"]}
out, clash = {}, set()
for rules, packs in PACKS.items():
    for p in packs:
        f = root / "extract" / f"{p}.json"
        if not f.exists(): continue
        for r in json.loads(f.read_text(encoding="utf-8")):
            if not r.get("key", "").startswith("!items!"): continue
            key = f'{r["type"]}|{r["name"]}'
            if p == "spells" and r["_id"] in spells: ref = "s:" + r["_id"]
            else:
                h = text_hash(norm(r.get("system", {}).get("description", {}).get("value") or ""))
                if h not in texts: continue
                ref = "t:" + h
            slot = out.setdefault(key, {})
            if rules in slot and slot[rules] != ref: clash.add((key, rules)); continue
            slot.setdefault(rules, ref)
for key, rules in clash:   # same name, different texts in one rules set: ambiguous, drop it
    out[key].pop(rules, None)
out = {k: v for k, v in out.items() if v}
(root / "data/byname.json").write_text(json.dumps(out, ensure_ascii=False, indent=0, sort_keys=True), encoding="utf-8")
print("byname", len(out), "ambiguous dropped", len(clash))
