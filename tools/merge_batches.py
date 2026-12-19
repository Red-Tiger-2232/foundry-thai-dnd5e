"""Check every work/out/batch_N.json and merge them into data/spells.json."""
import json, pathlib, re, subprocess, sys
root = pathlib.Path(__file__).resolve().parent.parent
data_p = root / "data/spells.json"
data = json.loads(data_p.read_text(encoding="utf-8"))
ok = True; merged = 0; warn = []
for inp in sorted((root / "work/in").glob("batch_*.json")):
    out = root / "work/out" / inp.name
    if not out.exists():
        print("MISSING", out.name); ok = False; continue
    r = subprocess.run([sys.executable, "-I", str(root / "tools/check_batch.py"), str(inp), str(out)], capture_output=True, text=True, encoding="utf-8")
    print(inp.name, r.stdout.strip().splitlines()[0] if r.stdout.strip() else r.stderr.strip()[:300])
    if r.returncode: ok = False; print(r.stdout); continue
    for k, v in json.loads(out.read_text(encoding="utf-8")).items():
        blob = v["desc"] + " ".join(v["gm"])
        if "คุณ" in blob: warn.append(f"{v['name']}: uses คุณ")
        if "—" in blob: warn.append(f"{v['name']}: em dash")
        data[k] = {"name": v["name"], "identifier": v["identifier"], "th": v["th"], "gm": v["gm"], "desc": v["desc"]}
        merged += 1
print("warnings:", len(warn)); print("\n".join(warn[:40]))
if "--write" in sys.argv and ok:
    data_p.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print("written", len(data) - 1, "spells")
elif not ok:
    sys.exit(1)
