"""Compact mechanics summary of a dnd5e spell for translators."""
def facts(sy):
    f = {"level": sy["level"], "school": sy["school"],
         "duration": f'{sy["duration"].get("value","")} {sy["duration"]["units"]}'.strip(),
         "range": f'{sy["range"].get("value","") or ""} {sy["range"]["units"]}'.strip(),
         "properties": sy.get("properties", [])}
    t = sy.get("target", {}).get("template", {})
    if t.get("type"): f["area"] = f'{t.get("size")} ft {t["type"]}'
    if sy.get("materials", {}).get("value"): f["materials"] = sy["materials"]["value"]
    acts = []
    for a in sy.get("activities", {}).values():
        d = {"type": a["type"], "name": a.get("name", "")}
        if a.get("attack"): d["attack"] = a["attack"].get("type")
        if a.get("save"): d["save"] = a["save"].get("ability")
        dmg = a.get("damage", {})
        parts = dmg.get("parts") or []
        if parts:
            d["damage"] = [(p.get("custom", {}).get("formula") if p.get("custom", {}).get("enabled") else
                            f'{p.get("number") or ""}d{p.get("denomination")}{("+" + p["bonus"]) if p.get("bonus") else ""}')
                           + " " + "/".join(p.get("types", [])) for p in parts]
            if dmg.get("onSave"): d["onSave"] = dmg["onSave"]
        if a.get("healing"): d["healing"] = True
        acts.append(d)
    f["activities"] = acts
    return f

