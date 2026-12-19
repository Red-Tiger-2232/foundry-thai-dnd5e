"""Flatten dnd5e lang/en.json into work/in/ui_N.json ([{key, path, en}]) and rebuild lang/th.json from work/out/ui_N.json."""
import json, os, pathlib, sys
root = pathlib.Path(__file__).resolve().parent.parent
en = json.loads(pathlib.Path(os.path.expandvars(r"%LOCALAPPDATA%/FoundryVTT/Data/systems/dnd5e/lang/en.json")).read_text(encoding="utf-8"))
def flat(o, path=()):
    if isinstance(o, dict):
        for k, v in o.items(): yield from flat(v, path + (k,))
    else: yield list(path), o
rows = [{"key": f"u{i:04d}", "path": p, "en": v} for i, (p, v) in enumerate(flat(en))]
if sys.argv[1] == "make":
    n = int(sys.argv[2]); per = -(-len(rows) // n)
    for i in range(n):
        (root / f"work/in/ui_{i+1}.json").write_text(json.dumps(rows[i*per:(i+1)*per], ensure_ascii=False, indent=0), encoding="utf-8")
    print(len(rows), "strings in", n, "batches")
elif sys.argv[1] == "build":
    th = {}
    for f in sorted((root / "work/out").glob("ui_*.json")): th.update(json.loads(f.read_text(encoding="utf-8")))
    # one term per concept across the 4 batches (whole-string by English, then safe substrings)
    WHOLE = {"Activity": "แอคทิวิตี", "Activities": "แอคทิวิตี", "Enchantment": "Enchantment", "Charges": "ชาร์จ",
             "Loot": "ของมีค่า", "Effect": "เอฟเฟกต์", "LR": "LR", "SR": "SR", "Species": "เผ่าพันธุ์",
             "Recharge": "Recharge", "Traits": "คุณลักษณะ", "TMP": "TMP"}
    SUB = [("การเสริมมนตร์", "Enchantment"), ("ประจุ", "ชาร์จ"), ("ของใช้สิ้นเปลือง", "ของสิ้นเปลือง")]
    for r in rows:
        k = r["key"]
        if k not in th: continue
        if r["en"] in WHOLE: th[k] = WHOLE[r["en"]]
        for a, b in SUB: th[k] = th[k].replace(a, b)
    out = {}; missing = 0
    for r in rows:
        v = th.get(r["key"])
        if v is None: missing += 1; continue
        cur = out
        for k in r["path"][:-1]: cur = cur.setdefault(k, {})
        cur[r["path"][-1]] = v
    (root / "lang").mkdir(exist_ok=True)
    (root / "lang/th.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("lang/th.json:", len(rows) - missing, "of", len(rows), "strings")
