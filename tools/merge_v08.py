"""Merge v0.8 outputs: nm2_* + mon_* -> data/names.json, gl_* -> data/terms.json, ui2_* -> lang files.
python tools/merge_v08.py [--write]"""
import json, glob, re, sys, pathlib
sys.stdout.reconfigure(encoding="utf-8")
root = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root / "tools"))
from unify_terms import unify
W = "--write" in sys.argv
TH = re.compile("[\u0E00-\u0E7F]")
load = lambda p: json.loads((root / p).read_text(encoding="utf-8"))
def save(p, d, indent=1): (root / p).write_text(json.dumps(d, ensure_ascii=False, indent=indent), encoding="utf-8")
names = load("data/names.json"); terms = load("data/terms.json")
n_new = n_mon = 0
for f in sorted(glob.glob(str(root / "work/out/nm2_*.json"))):
    for en, th in json.load(open(f, encoding="utf-8")).items():
        if th and th != en and TH.search(th) and en not in names and "[" not in en: names[en] = unify(th); n_new += 1
for f in sorted(glob.glob(str(root / "work/out/mon_*.json"))):
    for en, th in json.load(open(f, encoding="utf-8")).items():
        if th and TH.search(th): names[en] = th; n_mon += 1
n_gl = 0
for f in sorted(glob.glob(str(root / "work/out/gl_*.json"))):
    for en, th in json.load(open(f, encoding="utf-8")).items():
        if th and TH.search(th) and en not in terms and en not in names: terms[en] = unify(th); n_gl += 1
def setkey(d, key, val):
    if key in d and not isinstance(d[key], dict): d[key] = val; return True
    parts = key.split(".")
    for i in range(1, len(parts)):
        head = ".".join(parts[:i])
        if isinstance(d.get(head), dict) and setkey(d[head], ".".join(parts[i:]), val): return True
    return False
langs = {"dnd5e": ("lang/th.json", load("lang/th.json")), "core": ("lang/th-core.json", load("lang/th-core.json"))}
src = {e["key"]: e["file"] for f in glob.glob(str(root / "work/in/ui2_*.json")) for e in json.load(open(f, encoding="utf-8"))}
n_ui = miss = 0
for f in sorted(glob.glob(str(root / "work/out/ui2_*.json"))):
    for k, v in json.load(open(f, encoding="utf-8")).items():
        if not v or k not in src: continue
        if setkey(langs[src[k]][1], k, unify(v)): n_ui += 1
        else: miss += 1
print(f"names +{n_new} monsters {n_mon} terms +{n_gl} ui {n_ui} (not placed {miss})")
if W:
    save("data/names.json", names); save("data/terms.json", terms)
    for p, d in langs.values(): save(p, d, 2)
