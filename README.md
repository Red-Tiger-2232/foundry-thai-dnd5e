# D&D 5e ภาษาไทย (thai-dnd5e)

โมดูล Foundry VTT ที่แปลระบบ D&D 5e (dnd5e) เป็นภาษาไทย สำหรับผู้เล่นและ GM ที่อ่านภาษาอังกฤษไม่คล่อง

- คาถา สภาวะ ความสามารถของคลาส เผ่า ภูมิหลัง feat ไอเทม มอนสเตอร์ หนังสือกฎ ตารางสุ่ม เป็นภาษาไทย
- ชื่อคาถา สกิล ไอเทม เป็นภาษาอังกฤษเหมือนในหนังสือ **ชี้เมาส์จะเห็นชื่อไทย** (เปิดโหมดชื่อไทยได้ในตั้งค่า)
- ค่าความสามารถเป็นอังกฤษ (Strength, DEX …) ทั้งบนชีตและในคำอธิบาย คนที่เล่นอยู่แล้วไม่งง
- คาถามีกล่อง "ใครทอยอะไร" บอกว่าใครต้องทอยเซฟหรือทอยโจมตีอะไร GM อ่านแล้วตัดสินได้ทันที
- ปุ่ม แชท การ์ดทอยเต๋า และหน้าตาของ Foundry เป็นภาษาไทย
- ไม่แก้ข้อมูลในโลก ปิดโมดูลแล้วทุกอย่างกลับเป็นภาษาอังกฤษ

ต้องใช้ Foundry VTT v13 ขึ้นไป และระบบ dnd5e 5.0 ขึ้นไป (ทดสอบกับ Foundry v14 และ dnd5e 6.1.2)

## ติดตั้ง (ทำครั้งเดียว)

1. เปิด Foundry ไปที่แท็บ **Add-on Modules** แล้วกด **Install Module**
2. ช่อง **Manifest URL** ด้านล่างสุด วางลิงก์นี้แล้วกด **Install**

   ```
   https://github.com/Red-Tiger-2232/foundry-thai-dnd5e/releases/latest/download/module.json
   ```

3. เข้าโลกที่จะเล่น (GM) ไปที่ ⚙️ **Game Settings → Manage Modules** ติ๊ก **D&D 5e ภาษาไทย** แล้วกด Save
4. **ทุกคน** (GM และผู้เล่นแต่ละคน) ตั้งภาษาในเครื่องตัวเอง: ⚙️ → **Configure Settings → Core → Language → ภาษาไทย (Thai)** → Save

ผู้เล่นที่เข้ามาเล่นในโลกของ GM ไม่ต้องติดตั้งอะไร แค่ทำข้อ 4

## อัปเดต

เมื่อมีเวอร์ชันใหม่ ในแท็บ Add-on Modules ของหน้า setup กด **Update** ที่โมดูลนี้ (หรือ **Update All**)

## ตั้งค่า

ใน Configure Settings หมวดของโมดูล ตั้งได้ทีละเครื่อง:
- เปิด/ปิดภาษาไทย
- เปิด/ปิดกล่อง "ใครทอยอะไร"
- **ชื่อเป็นภาษาไทย** (ปิดอยู่): เปิดแล้วชื่อคาถา สกิล ไอเทม มอนสเตอร์ เป็นไทย ชี้เมาส์เห็นชื่ออังกฤษ เหมาะกับคนที่อ่านอังกฤษไม่ได้เลย
- **ค่าความสามารถเป็นภาษาอังกฤษ** (เปิดอยู่): Strength, DEX … ปิดแล้วเป็น พละกำลัง, คล่อง …

## เจอคำแปลแปลก ๆ

แคปหน้าจอแล้วบอกว่าเปิดจากเมนูไหน ส่งให้คนดูแลโมดูล หรือเขียนไว้ที่ [Issues](https://github.com/Red-Tiger-2232/foundry-thai-dnd5e/issues)

## ข้อจำกัด

- แปลเฉพาะเนื้อหา SRD ที่มากับระบบ dnd5e เนื้อหาจากหนังสือที่ซื้อ D&D Beyond หรือที่ GM เขียนเองยังเป็นภาษาอังกฤษ
- ถ้าแก้คำอธิบายของไอเทมหรือคาถาเอง ข้อความนั้นจะไม่ถูกแปล
- หน้าเลือกโลกและหน้าเข้าเกมของ Foundry ยังเป็นภาษาอังกฤษ

---

# สำหรับคนดูแลโมดูล

## ออก release ใหม่
1. แก้คำแปลแล้วรัน `python tools/build_data.py` ลองใน Foundry
2. เพิ่ม `version` ใน `module.json` (เช่น 0.8.0 → 0.8.1)
3. `python tools/make_release.py --repo OWNER/REPO` ได้ `dist/module.json` และ `dist/module.zip`
4. commit แล้ว push จากนั้นบน GitHub สร้าง Release ใหม่ tag `v<version>` แนบทั้งสองไฟล์จาก `dist/` แล้วกด Publish

## รายละเอียดเดิม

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
- คาถา 2014: ครบ 319 ตัว (จับคู่ด้วย id ใน `data/spells.json`)
- คาถา 2024, class/subclass features, เผ่า, ภูมิหลัง, feat, ไอเทม, มอนสเตอร์, ตัวละครสำเร็จรูป: ครบทุก pack ของ dnd5e (จับคู่ด้วย hash ของข้อความอังกฤษ ใน `data/texts.json` 7,263 ข้อความ)
- ฝั่ง GM (0.6.0): คำอธิบายเอฟเฟกต์ ประวัติมอนสเตอร์และตัวละคร ตารางสุ่มและผลลัพธ์ หนังสือกฎบทยาวใน compendium (2,390 ข้อความ)
- (0.7.0) ชื่อเป็นไทย ชี้เมาส์เห็นชื่ออังกฤษ: ค่าสถานะ สกิล คาถา ไอเทม ความสามารถ (ตั้งค่า "ชื่อเป็นภาษาไทย" ปิดได้ ใช้เมื่อภาษาเป็นไทย) ชื่อตัวละครคงเดิม
- ชื่อปุ่มแอคชัน 1,209 ชื่อเป็นไทยล้วน (`data/activities.json`), ชื่อคาถา/ไอเทม/สกิลเป็นอังกฤษ ชี้แล้วเห็นชื่อไทย (`data/names.json`), คำอังกฤษที่ปนในคำอธิบายแปลงเป็นไทย ชี้แล้วเห็นคำเดิม (`data/terms.json`)
- หน้าตาระบบ dnd5e: `lang/th.json` 4,122 ข้อความ และหน้าตา Foundry core: `lang/th-core.json` 3,645 ข้อความ (เลือกภาษา "ภาษาไทย (Thai)" ใช้ได้เมื่อเข้าเกมแล้ว หน้า setup/join ยังเป็นอังกฤษ)
- (0.9.5) ช่อง requirements ที่เป็นชื่อคลาส/เผ่าล้วน (Cleric, Elf …) เป็นไทยครบ และ UI ภาษาไทยของโมดูลเสริม: DDB Importer (`lang/th-ddb-importer.json`), libWrapper (`lang/th-lib-wrapper.json`), Plutonium (`lang/th-plutonium.json` ข้อความส่วนใหญ่ของ Plutonium ฝังในโค้ด แปลไม่ได้) โหลดเฉพาะเมื่อโมดูลนั้นเปิดอยู่
- ที่ยังเป็นอังกฤษ: ชื่อทุกอย่าง (ตั้งใจ), หน้า setup/join ของ Foundry, คำที่ระบบเติมตอนแสดงผล (เช่น creature, Fire), อาวุธที่มีแต่ปุ่มทอยไม่มีคำบรรยาย

ขั้นตอนแปล:
- คาถา 2014: `tools/make_batches.py` → แปลตาม `work/STYLE.md` → `tools/check_batch.py` → `tools/merge_batches.py --write`
- ข้อความอื่น: `tools/make_text_batches.py` → แปลตาม `work/STYLE.md` → `tools/check_text.py` → `tools/merge_text.py --write`
- UI ของ Foundry core: `tools/core_batches.py make N` → แปล → `tools/check_ui.py` → `tools/core_batches.py build`
- UI: `tools/ui_batches.py make N` → แปล → `tools/check_ui.py` → `tools/ui_batches.py build` → `tools/apply_uix.py`
- ข้อความฝั่ง GM: `tools/make_text_batches.py gm N` (กลุ่ม gm) ขั้นตอนเหมือนข้อความอื่น
- ทุกครั้งหลังรวม: `python tools/build_data.py` แล้วโหลดหน้า Foundry ใหม่

เนื้อหาแปลมาจาก SRD 5.1 / 5.2 (CC-BY-4.0) ดูรายละเอียดที่ LICENSE.md
