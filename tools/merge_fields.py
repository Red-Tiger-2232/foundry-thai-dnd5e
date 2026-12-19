"""work/out/fld_*.json + chat_*.json -> data/fields.json (exact English -> Thai)."""
import json, glob, re, sys, pathlib
sys.stdout.reconfigure(encoding="utf-8")
root = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root / "tools"))
from unify_terms import unify
out = {}
for f in sorted(glob.glob(str(root / "work/out/fld_*.json"))) + sorted(glob.glob(str(root / "work/out/chat_*.json"))):
    for en, th in json.load(open(f, encoding="utf-8")).items():
        if th and re.search("[\u0E00-\u0E7F]", th): out[en] = unify(th)
(root / "data/fields.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("fields", len(out))
