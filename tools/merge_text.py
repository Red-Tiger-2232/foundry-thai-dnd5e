"""Check all work/out/<group>_N.json and merge passing ones into data/texts.json.
Usage: python tools/merge_text.py [--write]"""
import json, pathlib, re, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from unify_terms import unify
NORMALIZE = [("(ต้องผูกพัน (attunement))", "(ต้อง attunement)"), ("ต้องผูกพัน (attunement)", "ต้อง attunement"), ("ประจุ (charge)", "ชาร์จ (charge)"), ("ประจุ", "ชาร์จ")]
GLOSS = re.compile(r"(\]\{)([A-Za-z'’ ,:/-]+?) \([\u0E00-\u0E7F ]+\)\}")
root = pathlib.Path(__file__).resolve().parent.parent
tp = root / "data/texts.json"
data = json.loads(tp.read_text(encoding="utf-8")) if tp.exists() else {}
bad = []
for inp in sorted((root / "work/in").glob("*_*.json")):
    if inp.name.startswith(("batch_", "ui_", "core_")): continue
    out = root / "work/out" / inp.name
    if not out.exists(): continue
    r = subprocess.run([sys.executable, "-I", str(root / "tools/check_text.py"), str(inp), str(out)], capture_output=True, text=True, encoding="utf-8")
    first = r.stdout.strip().splitlines()[0] if r.stdout.strip() else r.stderr[:200]
    print(inp.name, first if not r.returncode else "FAIL " + first)
    if r.returncode: bad.append(inp.name); continue
    for k, v in json.loads(out.read_text(encoding="utf-8")).items():
        # drop ad-hoc Thai glosses agents add to name labels: {Fireball (บอลไฟ)} -> {Fireball}
        v["desc"] = GLOSS.sub(r"\1\2}", v["desc"])
        for a, b in NORMALIZE: v["desc"] = v["desc"].replace(a, b)
        v["desc"] = unify(v["desc"])
        data[k] = {f: v[f] for f in ("desc", "th", "gm") if f in v}
if "--write" in sys.argv:
    tp.write_text(json.dumps(data, ensure_ascii=False, indent=0), encoding="utf-8")
    print("written", len(data), "texts")
sys.exit(1 if bad else 0)
