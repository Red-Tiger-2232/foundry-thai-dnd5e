"""List English terms glossed with more than one Thai rendering: "ไทย (English)"."""
import json, re, collections, pathlib, sys
sys.stdout.reconfigure(encoding="utf-8")
root = pathlib.Path(__file__).resolve().parent.parent
texts = [json.dumps(v, ensure_ascii=False) for v in json.loads((root/"data/texts.json").read_text(encoding="utf-8")).values()]
for v in json.loads((root/"data/spells.json").read_text(encoding="utf-8")).values():
    if isinstance(v, dict): texts.append(json.dumps(v, ensure_ascii=False))
pat = re.compile(r"([\u0E00-\u0E7F][\u0E00-\u0E7F ]{0,30}?)\s*\(([A-Za-z][A-Za-z' -]{2,40})\)")
m = collections.defaultdict(collections.Counter)
for t in texts:
    for th, en in pat.findall(re.sub(r"<[^>]+>", " ", t)):
        th = th.strip().split(" ")[-1] if len(th.strip().split(" ")) > 3 else th.strip()
        m[en.strip().lower()][th] += 1
rows = [(sum(c.values()), en, c) for en, c in m.items() if len(c) > 1 and sum(c.values()) >= 3]
for n, en, c in sorted(rows, reverse=True)[:int(sys.argv[1]) if len(sys.argv) > 1 else 120]:
    print(f"{n:4} {en}: " + " | ".join(f"{k}×{v}" for k, v in c.most_common(6)))
