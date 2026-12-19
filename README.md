# D&D 5e ภาษาไทย (thai-dnd5e)

โมดูล Foundry VTT สำหรับระบบ dnd5e ที่แสดงคำอธิบายคาถาและสภาวะ (SRD) เป็นภาษาไทย โดยชื่อยังคงเป็นภาษาอังกฤษ
ทุกคาถามีกล่องสรุป "ใครทอยอะไร" อยู่บนสุดของคำอธิบาย

- แปลในหน่วยความจำเท่านั้น ไม่เขียนลงข้อมูลในโลก ปิดโมดูลแล้วกลับเป็นภาษาอังกฤษ
- จับคู่คาถาจาก `_stats.compendiumSource` (Compendium.dnd5e.spells) ถ้าไม่มี ใช้ `system.identifier` และใช้เฉพาะคาถาตามกฎปี 2014
- สภาวะมีทั้งฉบับ 2014 (`dnd5e.rules` Appendix A) และ 2024 (`dnd5e.content24` Rules Glossary)
- ตั้งค่าได้ทีละเครื่อง (client): เปิด/ปิดภาษาไทย และเปิด/ปิดกล่อง "ใครทอยอะไร"
- ถ้าไม่อยากให้คาถาไหนถูกแปล ให้ตั้ง flag `thai-dnd5e.keepEnglish = true` บนไอเทมนั้น

## เพิ่มคำแปล
1. แก้ `data/spells.json` (key คือ id ของไอเทมใน `dnd5e.spells`) หรือ `data/conditions.json` (key คือ id ของหน้า journal)
2. รัน `python tools/build_data.py` ซึ่งจะสร้าง `scripts/data.mjs`
3. โหลดหน้า Foundry ใหม่

ดึงข้อมูลต้นฉบับออกมาจาก pack ได้ด้วย `tools/dump_pack.cjs` (รันผ่าน Foundry.exe โดยตั้ง `ELECTRON_RUN_AS_NODE=1`) ผลจะอยู่ใน `extract/` ซึ่งไม่ได้เก็บใน git

## ความคืบหน้า
- สภาวะ: 2014 ครบ 16 หน้า, 2024 ครบ 15 สภาวะหลัก
- คาถา 2014: ครบ 319 ตัว (Spells (SRD))
- ยังไม่ได้ทำ: คาถา 2024 (spells24), class features, ไอเทม, มอนสเตอร์, หน้าตาระบบ (UI)

แปลเป็นชุดด้วย `tools/make_batches.py` → แปลตาม `work/STYLE.md` → `tools/check_batch.py` → `tools/merge_batches.py --write`

เนื้อหาแปลมาจาก SRD 5.1 / 5.2 (CC-BY-4.0) ดูรายละเอียดที่ LICENSE.md
