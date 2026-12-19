"""Check a translated text batch: python tools/check_text.py work/in/<g>_N.json work/out/<g>_N.json"""
import sys; sys.stdout.reconfigure(encoding="utf-8")
import json, re, sys
src = {e["key"]: e for e in json.load(open(sys.argv[1], encoding="utf-8"))}
try:
    out = json.load(open(sys.argv[2], encoding="utf-8"))
except Exception as e:
    sys.exit(f"FAIL: output is not valid JSON: {e}")
ENR = re.compile(r"(@[A-Za-z]+\[[^\]]*\]|&amp;[A-Za-z]+\[[^\]]*\]|&[A-Za-z]+\[[^\]]*\]|\[\[[^\]]*\]\])")
strip = lambda xs: sorted(re.sub(r"\]\{.*$", "]", x) for x in xs)
problems = []
import pathlib
ACCEPT = set(pathlib.Path(__file__).resolve().parent.parent.joinpath("work/accept.txt").read_text(encoding="utf-8").split()) if pathlib.Path(__file__).resolve().parent.parent.joinpath("work/accept.txt").exists() else set()
for k, e in src.items():
    if k not in out: problems.append(f"{k} {e['name']}: missing"); continue
    v = out[k]; name = e["name"]
    if not isinstance(v, dict) or not isinstance(v.get("desc"), str): problems.append(f"{k} {name}: value must be {{\"desc\": ...}}"); continue
    if e["type"] == "spell":
        if not v.get("th") or not isinstance(v.get("gm"), list) or not 1 <= len(v["gm"]) <= 5:
            problems.append(f"{k} {name}: spell needs th and gm (1-5 lines)")
        elif any("<" in g for g in v["gm"]): problems.append(f"{k} {name}: gm lines must be plain text")
    if k not in ACCEPT and strip(ENR.findall(e["desc"])) != strip(ENR.findall(v["desc"])):
        problems.append(f"{k} {name}: enrichers differ\n   en={ENR.findall(e['desc'])}\n   th={ENR.findall(v['desc'])}")
    for t in ("p", "ul", "ol", "li", "table", "tr", "td", "th", "section", "div", "h3", "h4"):
        if len(re.findall(fr"<{t}\b", v["desc"])) != len(re.findall(fr"</{t}>", v["desc"])):
            problems.append(f"{k} {name}: <{t}> open/close mismatch")
        if len(re.findall(fr"<{t}\b", v["desc"])) != len(re.findall(fr"<{t}\b", e["desc"])):
            problems.append(f"{k} {name}: <{t}> count differs from English")
    LBL = re.compile(r"(?<=\])\{[^{}]*\}")  # link labels are often names, which stay English
    text = re.sub(ENR, "", LBL.sub("", re.sub(r"<[^>]+>", " ", v["desc"])))
    en_text = re.sub(ENR, "", LBL.sub("", re.sub(r"<[^>]+>", " ", e["desc"])))
    thai = len(re.findall(r"[\u0E00-\u0E7F]", text)); latin = len(re.findall(r"[A-Za-z]", text))
    en_letters = len(re.findall(r"[A-Za-z]", en_text))
    if k not in ACCEPT and en_letters > 40 and (thai < 5 or latin > thai * 1.2):
        problems.append(f"{k} {name}: looks untranslated (thai {thai}, latin {latin})")
for k in out:
    if k not in src: problems.append(f"{k}: key not in input")
print("\n".join(problems) if problems else f"OK {len(out)}/{len(src)}")
sys.exit(1 if problems else 0)
