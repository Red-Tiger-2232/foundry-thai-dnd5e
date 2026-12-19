"""Check: python tools/check_fld.py work/in/fld_N.json work/out/fld_N.json (also chat_N)"""
import sys, json, re; sys.stdout.reconfigure(encoding="utf-8")
src = [e["en"] for e in json.load(open(sys.argv[1], encoding="utf-8"))]
try: out = json.load(open(sys.argv[2], encoding="utf-8"))
except Exception as e: sys.exit(f"FAIL: not valid JSON: {e}")
bad = []
for en in src:
    v = out.get(en)
    if not isinstance(v, str) or not v.strip(): bad.append(f"missing: {en[:60]}"); continue
    if not re.search("[\u0E00-\u0E7F]", v): bad.append(f"no Thai: {en[:60]}")
    for tok in re.findall(r"\[\[.*?\]\]|@\w+\[[^\]]*\]|&Reference\[[^\]]*\]", en):
        if tok not in v: bad.append(f"lost {tok[:40]} in: {en[:40]}")
    if len(re.findall(r"<\w", en)) != len(re.findall(r"<\w", v)): bad.append(f"tag count differs: {en[:50]}")
bad += [f"extra key: {k[:60]}" for k in out if k not in src]
print("\n".join(bad[:60]) if bad else f"OK {len(out)}/{len(src)}")
sys.exit(1 if bad else 0)
