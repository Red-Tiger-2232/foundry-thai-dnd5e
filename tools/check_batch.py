"""Check a translated batch: python tools/check_batch.py work/in/batch_N.json work/out/batch_N.json"""
import json, re, sys
src = {e["id"]: e for e in json.load(open(sys.argv[1], encoding="utf-8"))}
try:
    out = json.load(open(sys.argv[2], encoding="utf-8"))
except Exception as e:
    sys.exit(f"FAIL: output is not valid JSON: {e}")
ENR = re.compile(r"(@[A-Za-z]+\[[^\]]*\]|&amp;[Rr]eference\[[^\]]*\]|\[\[[^\]]*\]\]|&amp;[A-Za-z]+\[[^\]]*\])")
TAG = re.compile(r"<(/?)(p|ul|ol|li|table|tr|td|th|thead|tbody|strong|em)\b")
problems = []
for k in src:
    if k not in out: problems.append(f"{k} {src[k]['name']}: missing")
for k, v in out.items():
    if k not in src: problems.append(f"{k}: not in input"); continue
    name = src[k]["name"]
    for f in ("name", "identifier", "th", "gm", "desc"):
        if f not in v: problems.append(f"{k} {name}: field {f} missing")
    if problems and problems[-1].startswith(f"{k} "): continue
    if v["name"] != name or v["identifier"] != src[k]["identifier"]: problems.append(f"{k} {name}: name/identifier changed")
    if not isinstance(v["gm"], list) or not 1 <= len(v["gm"]) <= 5: problems.append(f"{k} {name}: gm must be 1-5 lines")
    if any("<" in g for g in v["gm"]): problems.append(f"{k} {name}: gm lines must be plain text")
    a = sorted(ENR.findall(src[k]["desc"])); b = sorted(ENR.findall(v["desc"]))
    # links may get Thai labels; compare the target part only
    strip = lambda xs: sorted(re.sub(r"\]\{.*$", "]", x) for x in xs)
    if strip(a) != strip(b): problems.append(f"{k} {name}: enrichers differ\n   en={a}\n   th={b}")
    for t in ("p", "ul", "li", "table", "tr", "td"):
        o = len(re.findall(fr"<{t}\b", v["desc"])); c = len(re.findall(fr"</{t}>", v["desc"]))
        if o != c: problems.append(f"{k} {name}: <{t}> open {o} close {c}")
    text = re.sub(ENR, "", re.sub(r"<[^>]+>", " ", v["desc"]))
    thai = len(re.findall(r"[\u0E00-\u0E7F]", text)); latin = len(re.findall(r"[A-Za-z]", text))
    if thai < 20 or latin > thai * 0.6: problems.append(f"{k} {name}: looks untranslated (thai {thai}, latin {latin})")
print("\n".join(problems) if problems else f"OK {len(out)}/{len(src)}")
sys.exit(1 if problems else 0)
