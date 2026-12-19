"""Split untranslated SRD 2014 spells into balanced batch files work/in/batch_N.json."""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
root = pathlib.Path(__file__).resolve().parent.parent
N = int(sys.argv[1]) if len(sys.argv) > 1 else 6
src = json.loads((root / "extract/spells.json").read_text(encoding="utf-8"))
done = json.loads((root / "data/spells.json").read_text(encoding="utf-8"))

from spellfacts import facts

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
