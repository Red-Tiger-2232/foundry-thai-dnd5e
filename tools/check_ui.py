"""python tools/check_ui.py work/in/ui_N.json work/out/ui_N.json"""
import json, re, sys
src = {r["key"]: r for r in json.load(open(sys.argv[1], encoding="utf-8"))}
try: out = json.load(open(sys.argv[2], encoding="utf-8"))
except Exception as e: sys.exit(f"FAIL: not valid JSON: {e}")
PH = re.compile(r"\{[^{}\s]*\}|%s|%d|<[^>]+>|@[A-Za-z]+\[[^\]]*\]|&[A-Za-z]+\[[^\]]*\]|\[\[[^\]]*\]\]")
problems = []
for k, r in src.items():
    if k not in out: problems.append(f"{k} {'.'.join(r['path'])}: missing"); continue
    v = out[k]
    if not isinstance(v, str) or (r["en"] and not v.strip()): problems.append(f"{k}: must be a non-empty string"); continue
    if sorted(PH.findall(str(r["en"]))) != sorted(PH.findall(v)):
        problems.append(f"{k} {'.'.join(r['path'])}: placeholders/tags differ en={PH.findall(str(r['en']))} th={PH.findall(v)}")
for k in out:
    if k not in src: problems.append(f"{k}: key not in input")
print("\n".join(problems) if problems else f"OK {len(out)}/{len(src)}")
sys.exit(1 if problems else 0)
