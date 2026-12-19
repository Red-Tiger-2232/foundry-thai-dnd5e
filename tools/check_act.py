"""Check: python tools/check_act.py work/in/act_N.json work/out/act_N.json  (also flav_1)"""
import sys; sys.stdout.reconfigure(encoding="utf-8")
import json, re
src = [e["en"] for e in json.load(open(sys.argv[1], encoding="utf-8"))]
try: out = json.load(open(sys.argv[2], encoding="utf-8"))
except Exception as e: sys.exit(f"FAIL: not valid JSON: {e}")
flavor = "flav_" in sys.argv[1]
ENR = re.compile(r"(@[A-Za-z]+\[[^\]]*\]|&[A-Za-z]+\[[^\]]*\]|\[\[[^\]]*\]\])")
TH = re.compile("[\u0E00-\u0E7F]")
bad = []
for en in src:
    v = out.get(en)
    if not isinstance(v, str) or not v.strip(): bad.append(f"missing: {en}"); continue
    if flavor:
        if sorted(ENR.findall(en)) != sorted(ENR.findall(v)): bad.append(f"enrichers differ: {en} -> {v}")
        if len(re.sub(ENR, "", en)) > 12 and not TH.search(v): bad.append(f"not Thai: {en}")
    else:
        if v == en: continue
        if not v.endswith(f" ({en})") or not TH.search(v[: -len(en) - 3]):
            bad.append(f"must be 'ไทย ({en})' or exactly the English: {v}")
        if "<" in v: bad.append(f"no HTML in names: {v}")
for k in out:
    if k not in src: bad.append(f"extra key: {k}")
kept = sum(1 for en in src if out.get(en) == en)
print("\n".join(bad) if bad else f"OK {len(out)}/{len(src)} (kept English: {kept})")
sys.exit(1 if bad else 0)
