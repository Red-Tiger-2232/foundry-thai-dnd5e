"""v0.8 'all Thai' batches: work/in/nm2_N (names), mon_N (monster names), ui2_N (UI strings), gl_N (glossary)."""
import json, glob, os, re, pathlib, collections
root = pathlib.Path(__file__).resolve().parent.parent
os.chdir(root)
L = os.environ["LOCALAPPDATA"]
names = json.load(open("data/names.json", encoding="utf-8")); terms = json.load(open("data/terms.json", encoding="utf-8"))
have = set(names) | set(terms)
TH = re.compile("[\u0E00-\u0E7F]")
def dump(prefix, rows, n):
    size = -(-len(rows) // n)
    for i in range(n):
        json.dump(rows[i*size:(i+1)*size], open(f"work/in/{prefix}_{i+1}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(prefix, len(rows), "x", n)

# ---- names: effects, journals, pages, tables, results, folders, advancement titles, pack labels
nm = collections.OrderedDict(); mon = {}; chars = set()
def add(en, kind, ctx=""):
    en = (en or "").strip()
    if not en or en in have or not re.search("[A-Za-z]{2}", en) or en in nm: return
    nm[en] = {"en": en, "kind": kind, "ctx": ctx[:120]}
for f in sorted(glob.glob("extract/*.json")):
    pk = os.path.basename(f)[:-5]
    recs = json.load(open(f, encoding="utf-8"))
    byid = {r["key"].split("!")[-1].split(".")[0]: r for r in recs}
    for r in recs:
        k = r["key"].split("!")[1]; n = r.get("name")
        sysd = r.get("system") or {}
        if k == "actors":
            if r.get("type") == "character": chars.add(n)
            else:
                d = sysd.get("details") or {}; t = d.get("type") or {}
                if isinstance(t, str): t = {"value": t}
                mon[n] = {"en": n, "old": names.get(n, ""), "type": (t.get("value") or "") + ("/" + t["subtype"] if t.get("subtype") else ""),
                          "cr": d.get("cr"), "size": ((sysd.get("traits") or {}).get("size") if isinstance(sysd.get("traits"), dict) else None), "pack": pk}
        elif k.endswith("effects"): add(n, "effect", f"on {byid.get(r['key'].split('!')[-1].split('.')[0], {}).get('name', '')}")
        elif k == "journal": add(n, "journal", pk)
        elif k == "journal.pages": add(n, "page", "in " + byid.get(r["key"].split("!")[-1].split(".")[0], {}).get("name", ""))
        elif k == "tables": add(n, "table", pk)
        elif k == "tables.results":
            t = r.get("description") or r.get("text") or n
            if t and not TH.search(t) and len(t) < 60 and "<" not in t: add(t, "table result", "")
        elif k == "folders": add(n, "folder", pk)
        a = sysd.get("advancement")
        if a:
            for x in (a.values() if isinstance(a, dict) else a):
                add((x or {}).get("title"), "advancement title", f"on {n}")
s = json.load(open(L + "/FoundryVTT/Data/systems/dnd5e/system.json", encoding="utf-8"))
for p in s["packs"]: add(p["label"], "compendium title")
def walkf(fs):
    for f in fs: add(f["name"], "compendium group"); walkf(f.get("folders", []))
walkf(s.get("packFolders", []))
for x in ["Gnome, Rock", "Forest Gnome", "Rock Gnome"]: add(x, "species")
dump("nm2", list(nm.values()), 4)
mons = sorted(mon.values(), key=lambda e: e["en"])
dump("mon", mons, 2)
json.dump(sorted(chars), open("work/tmp/pc_names.json", "w", encoding="utf-8"), ensure_ascii=False)

# ---- UI strings with English left
def fl(d, p=""):
    for k, v in d.items():
        if isinstance(v, dict): yield from fl(v, p + k + ".")
        else: yield p + k, v
SKIPKEY = re.compile(r"^DND5E\.(Ability|Skill)(Str|Dex|Con|Int|Wis|Cha|Acr|Ani|Arc|Ath|Dec|His|Ins|Inv|Itm|Med|Nat|Per|Prc|Prf|Rel|Slt|Ste|Sur)(Abbr)?$|^SOURCE\.|^THEME\.foundry$|^COMMON\.FoundryVirtualTabletop$")
ui = []
for name, enp, thp in [("dnd5e", L + "/FoundryVTT/Data/systems/dnd5e/lang/en.json", "lang/th.json"),
                       ("core", L + "/Programs/Foundry Virtual Tabletop/resources/app/public/lang/en.json", "lang/th-core.json")]:
    en = dict(fl(json.load(open(enp, encoding="utf-8")))); th = dict(fl(json.load(open(thp, encoding="utf-8"))))
    for k, v in th.items():
        if not isinstance(v, str) or SKIPKEY.search(k): continue
        clean = re.sub(r"\{[^}]*\}|<[^>]+>|&\w+;|%\w", "", v)
        if re.search(r"(?<![\w@./-])[A-Za-z]{2,}", clean):
            ui.append({"file": name, "key": k, "en": en.get(k, ""), "th": v})
dump("ui2", ui, 3)

# ---- glossary of English words left inside Thai descriptions
g = [e for e in json.load(open("work/tmp/gloss_cand.json", encoding="utf-8"))
     if not re.search(r"\bapply\b|^false$|^reference$|^Reference$|^of$|^the$|^and$", e["en"])]
dump("gl", g, 3)
