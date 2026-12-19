"""One Thai word per English term across all translated data.
RULES are plain replacements (variant -> canonical), applied in order.
Also used by merge_text.py so later merges stay consistent.
Usage: python tools/unify_terms.py [--write]"""
import json, pathlib, re, sys
RULES = [
    ("ออร์ก", "ออร์ค"), ("อาวุธสงคราม", "อาวุธชั้นสูง"), ("ตัวระบุ", "รหัสอ้างอิง"),
    # planes: ระนาบ family (พหุภพ for multiverse)
    ("พหุจักรวาล", "พหุภพ"), ("ระนาบภพ", "ระนาบ"), ("ภพอีเธอเรียล", "ระนาบอีเธอเรียล"),
    ("ภพเบื้องล่าง", "ระนาบเบื้องล่าง"), ("ระนาบชั้นล่าง", "ระนาบเบื้องล่าง"), ("ภพล่าง", "ระนาบเบื้องล่าง"),
    ("ภพเบื้องบน", "ระนาบเบื้องบน"), ("ภพชั้นใน", "ระนาบชั้นใน"), ("ภพชั้นนอก", "ระนาบชั้นนอก"),
    ("ภพทางผ่าน", "ระนาบทางผ่าน"), ("ภพย่อย", "ระนาบย่อย"), ("มิติย่อย", "ระนาบย่อย"),
    ("มิติเล็ก", "ระนาบย่อย"), ("กึ่งระนาบ", "ระนาบย่อย"), ("ต่างภพ", "ต่างระนาบ"),
    # spellbook, schools, familiar
    ("ตำราเวท", "สมุดคาถา"), ("ตำราคาถา", "สมุดคาถา"),
    ("โรงเรียนเวท", "สำนักเวท"), ("เวทสายทำนาย", "เวทพยากรณ์"),
    ("สายทำนาย", "สายพยากรณ์"), ("สายเวทพยากรณ์", "สายพยากรณ์"), ("สัตว์คู่ใจ", "สัตว์รับใช้"),
    # conditions / combat
    ("จับล็อก", "จับยึด"), ("สภาพทรงตัว", "อาการคงที่"), ("อาวุธชั่วคราว", "อาวุธจำเป็น"),
    # alignment
    ("แนวทาง (Alignment)", "แนวทางนิสัย (Alignment)"), ("แนวทาง (alignment)", "แนวทางนิสัย (alignment)"),
    ("แนวทางนิสัยนิสัย", "แนวทางนิสัย"),
    # treasure themes
    ("อาวุธยุทธภัณฑ์", "อาวุธและเกราะ"), ("ยุทโธปกรณ์", "อาวุธและเกราะ"),
    ("เครื่องมือเวท (Implements)", "เครื่องมือเครื่องใช้ (Implements)"),
    ("ของเวท (Arcana)", "ของเวทมนตร์ (Arcana)"),
    # misc
    ("กับดักร้ายแรง", "กับดักอันตรายถึงตาย"), ("บาดแผลนรก", "แผลนรก"), ("แผลนรก", "บาดแผลนรก"),
    ("จุดรับรู้", "จุดรับภาพ"), ("ลมหายใจมังกร (breath weapon)", "ลมหายใจอาวุธ (breath weapon)"),
    ("ระดับสะดวกสบาย", "ระดับสบาย"),
]
def unify(s: str) -> str:
    for a, b in RULES: s = s.replace(a, b)
    return s
def walk(o):
    if isinstance(o, str): return unify(o)
    if isinstance(o, list): return [walk(x) for x in o]
    if isinstance(o, dict): return {k: walk(v) for k, v in o.items()}
    return o
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    root = pathlib.Path(__file__).resolve().parent.parent
    files = [root / f"data/{n}.json" for n in ("texts", "spells", "names", "activities", "meanings", "conditions", "terms", "fields")] + [root / "lang/th.json", root / "lang/th-core.json"]
    for f in files:
        raw = f.read_text(encoding="utf-8"); d = json.loads(raw); nd = walk(d)
        n = sum(raw.count(a) for a, _ in RULES)
        if nd != d and "--write" in sys.argv:
            f.write_text(json.dumps(nd, ensure_ascii=False, indent=(2 if raw.startswith('{\n  "') else 1 if raw.startswith('{\n "') else 0)), encoding="utf-8")
        print(f.name, "hits", n, "changed" if nd != d else "same")
