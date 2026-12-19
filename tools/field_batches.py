"""Short item text fields (materials, conditions, hints...) and NPC chat descriptions -> work/in/fld_N / chat_N.
Agents write {english: thai}. Merged into data/fields.json, matched by exact English text."""
import json, glob, re, collections, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
FIELDS = re.compile(r"^\.(materials\.value|requirements|unidentified\.(name|description)|description\.chat|target\.affects\.special|activation\.condition|range\.special|duration\.special"
                    r"|activities\.\*\.(activation\.condition|target\.affects\.special|description\.chatFlavor|roll\.name|range\.special|duration\.special|profiles\[\]\.name)"
                    r"|advancement(\.\*|\[\])\.(hint|name))$")
TH = re.compile("[\u0E00-\u0E7F]")
def walk(o, p):
    if isinstance(o, dict):
        for k, v in o.items(): yield from walk(v, p + "." + k)
    elif isinstance(o, list):
        for v in o: yield from walk(v, p + "[]")
    elif isinstance(o, str): yield p, o
short = collections.OrderedDict(); html = collections.OrderedDict()
names = json.loads((root / "data/names.json").read_text(encoding="utf-8"))
for f in sorted(glob.glob(str(root / "extract/*.json"))):
    for r in json.load(open(f, encoding="utf-8")):
        if not (r["key"].startswith("!items") or r["key"].startswith("!actors.items")): continue
        for p, v in walk(r.get("system") or {}, ""):
            p = re.sub(r"\.[A-Za-z0-9]{16}", ".*", p)
            if not FIELDS.match(p) or not re.search("[A-Za-z]{3}", v) or TH.search(v) or v in names: continue
            if v.strip().startswith("<") or len(v) > 200:
                html.setdefault(v, {"en": v, "field": p, "item": r.get("name")})
            else:
                short.setdefault(v, {"en": v, "field": p, "item": r.get("name")})
def dump(prefix, rows, n):
    size = -(-len(rows) // n)
    for i in range(n):
        (root / f"work/in/{prefix}_{i+1}.json").write_text(json.dumps(rows[i*size:(i+1)*size], ensure_ascii=False, indent=1), encoding="utf-8")
    print(prefix, len(rows), "x", n)
dump("fld", list(short.values()), 3); dump("chat", list(html.values()), 2)
