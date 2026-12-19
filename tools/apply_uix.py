"""Apply work/out/uix_*.json (leftover English dnd5e UI strings, keyed by i18n path) onto lang/th.json.
Run after tools/ui_batches.py rebuilds lang/th.json."""
import json, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
lang = json.loads((root / "lang/th.json").read_text(encoding="utf-8"))
n = 0
for f in sorted((root / "work/out").glob("uix_*.json")):
    for path, th in json.loads(f.read_text(encoding="utf-8")).items():
        # keys may themselves contain dots ("DND5E.AbilityStr" at top level), so match the longest key at each level
        node, rest = lang, path
        while isinstance(node, dict) and rest:
            key = next((k for k in sorted(node, key=len, reverse=True) if rest == k or rest.startswith(k + ".")), None)
            if key is None: break
            if rest == key:
                if isinstance(node[key], str): node[key] = th; n += 1
                break
            node, rest = node[key], rest[len(key) + 1:]
(root / "lang/th.json").write_text(json.dumps(lang, ensure_ascii=False, indent=2), encoding="utf-8")
print("applied", n)
