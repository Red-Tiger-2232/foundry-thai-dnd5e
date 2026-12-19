"""Flatten Foundry core lang/en.json into work/in/core_N.json ([{key, path, en}]) and rebuild lang/th-core.json from work/out/core_N.json."""
import json, os, pathlib, re, sys
root = pathlib.Path(__file__).resolve().parent.parent
en = json.loads(pathlib.Path(os.path.expandvars(r"%LOCALAPPDATA%/Programs/Foundry Virtual Tabletop/resources/app/public/lang/en.json")).read_text(encoding="utf-8"))
def flat(o, path=()):
    if isinstance(o, dict):
        for k, v in o.items(): yield from flat(v, path + (k,))
    else: yield list(path), o
rows = [{"key": f"c{i:04d}", "path": p, "en": v} for i, (p, v) in enumerate(flat(en))]
if sys.argv[1] == "make":
    n = int(sys.argv[2]); per = -(-len(rows) // n)
    for i in range(n):
        (root / f"work/in/core_{i+1}.json").write_text(json.dumps(rows[i*per:(i+1)*per], ensure_ascii=False, indent=0), encoding="utf-8")
    print(len(rows), "strings in", n, "batches")
elif sys.argv[1] == "build":
    th = {}
    for f in sorted((root / "work/out").glob("core_*.json")): th.update(json.loads(f.read_text(encoding="utf-8")))
    # one term per concept across the 6 batches (whole-string by English)
    WHOLE = {"Active Effect": "เอฟเฟกต์", "Active Effects": "เอฟเฟกต์", "Behavior": "พฤติกรรม", "Behaviors": "พฤติกรรม",
             "Map Note": "หมุดโน้ต", "Map Notes": "หมุดโน้ต", "Note": "หมุดโน้ต", "Notes": "หมุดโน้ต",
             "World": "เวิลด์", "Worlds": "เวิลด์"}
    SUB = [("Active Effects", "เอฟเฟกต์"), ("Active Effect", "เอฟเฟกต์"), ("Behaviors", "พฤติกรรม"), ("Behavior", "พฤติกรรม"),
           ("Documents", "เอกสาร"), ("Document", "เอกสาร"), ("หมุดแผนที่", "หมุดโน้ต"), ("โลก", "เวิลด์")]
    for r in rows:
        k = r["key"]
        if k not in th: continue
        if isinstance(r["en"], list): th[k] = r["en"]; continue  # arrays stay English
        if r["en"] in WHOLE: th[k] = WHOLE[r["en"]]
        for a, b in SUB: th[k] = th[k].replace(a, b)
        for w in ("เอกสาร", "เอฟเฟกต์", "พฤติกรรม"):  # drop spaces left around the old English word inside Thai text
            th[k] = re.sub(r"(?<=[\u0E00-\u0E7F]) " + w, w, th[k]); th[k] = re.sub(w + r" (?=[\u0E00-\u0E7F])", w, th[k])
    out = {}; missing = 0
    for r in rows:
        v = th.get(r["key"])
        if v is None: missing += 1; continue
        cur = out
        for k in r["path"][:-1]: cur = cur.setdefault(k, {})
        cur[r["path"][-1]] = v
    (root / "lang").mkdir(exist_ok=True)
    (root / "lang/th-core.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("lang/th-core.json:", len(rows) - missing, "of", len(rows), "strings")
