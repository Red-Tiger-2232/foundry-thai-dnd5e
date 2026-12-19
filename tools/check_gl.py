"""Check: python tools/check_gl.py work/in/gl_N.json work/out/gl_N.json ("" = skip)"""
import sys, json, re; sys.stdout.reconfigure(encoding="utf-8")
src = [e["en"] for e in json.load(open(sys.argv[1], encoding="utf-8"))]
try: out = json.load(open(sys.argv[2], encoding="utf-8"))
except Exception as e: sys.exit(f"FAIL: not valid JSON: {e}")
bad = [f"missing: {k}" for k in src if k not in out]
bad += [f"not Thai: {k} -> {v}" for k, v in out.items() if v and not re.search("[\u0E00-\u0E7F]", v)]
bad += [f"extra key: {k}" for k in out if k not in src]
print("\n".join(bad[:60]) if bad else f"OK {len(out)}/{len(src)} (skipped {sum(1 for v in out.values() if not v)})")
sys.exit(1 if bad else 0)
