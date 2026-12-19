"""Check: python tools/check_ui2.py work/in/ui2_N.json work/out/ui2_N.json"""
import sys, json, re; sys.stdout.reconfigure(encoding="utf-8")
src = {e["key"]: e for e in json.load(open(sys.argv[1], encoding="utf-8"))}
try: out = json.load(open(sys.argv[2], encoding="utf-8"))
except Exception as e: sys.exit(f"FAIL: not valid JSON: {e}")
bad = []
for k, e in src.items():
    v = out.get(k)
    if not isinstance(v, str) or not v.strip(): bad.append(f"missing: {k}"); continue
    for ph in re.findall(r"\{[^}]*\}|%\w|<[^>]+>|@\w+", e["en"]):
        if ph.startswith("<"): ph = re.match(r"<\/?\w+", ph).group(0)
        if ph not in v: bad.append(f"placeholder {ph} lost: {k}")
for k in out:
    if k not in src: bad.append(f"extra key: {k}")
print("\n".join(bad[:60]) if bad else f"OK {len(out)}/{len(src)}")
sys.exit(1 if bad else 0)
