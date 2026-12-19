"""Check: python tools/check_names.py work/in/names_N.json work/out/names_N.json"""
import sys; sys.stdout.reconfigure(encoding="utf-8")
import json, re
src = [e["en"] for e in json.load(open(sys.argv[1], encoding="utf-8"))]
try: out = json.load(open(sys.argv[2], encoding="utf-8"))
except Exception as e: sys.exit(f"FAIL: not valid JSON: {e}")
bad = []
for en in src:
    v = out.get(en)
    if not isinstance(v, str) or not v.strip(): bad.append(f"missing: {en}"); continue
    if not re.search("[\u0E00-\u0E7F]", v): bad.append(f"no Thai: {en} -> {v}")
    if "<" in v or en in v and len(en) > 3: bad.append(f"Thai only, no English copy/HTML: {en} -> {v}")
for k in out:
    if k not in src: bad.append(f"extra key: {k}")
print("\n".join(bad[:60]) if bad else f"OK {len(out)}/{len(src)}")
sys.exit(1 if bad else 0)
