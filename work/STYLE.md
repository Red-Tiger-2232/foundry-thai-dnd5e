# คู่มือแปลคาถา D&D 5e (SRD 5.1) เป็นภาษาไทย

ผู้อ่านคือ GM และผู้เล่นชาวไทยที่กำลังเล่นอยู่กลางเกม ต้องอ่านเร็ว เข้าใจทันทีว่าใครทอยอะไร

## รูปแบบผลลัพธ์
ไฟล์ JSON เป็น object เดียว key คือ `id` ของคาถา ค่าเป็น:
```json
"<id>": {
  "name": "<ชื่ออังกฤษเดิม ห้ามแก้>",
  "identifier": "<identifier เดิม ห้ามแก้>",
  "th": "<ชื่อไทยสั้น ๆ 1-4 คำ>",
  "gm": ["<บรรทัดสรุป 1>", "..."],
  "desc": "<คำอธิบายเต็มภาษาไทย เป็น HTML>"
}
```
ดูตัวอย่างจริง 11 คาถาใน `data/spells.json` (Sleep, Charm Person, Thunderwave, Grease ฯลฯ) และเขียนให้ระดับภาษาและรูปแบบเดียวกัน

## gm: กล่อง "ใครทอยอะไร" (1-5 บรรทัด ข้อความล้วน ห้ามมี HTML)
- บรรทัดแรกตอบว่า **ใครทอยอะไร**:
  - ผู้ร่ายทอยโจมตีเวท (melee/ranged spell attack) เทียบ AC
  - เป้าทอยเซฟ XXX เทียบ spell save DC ของผู้ร่าย
  - หรือบอกว่า "ไม่มีเซฟ ไม่ต้องทอยโจมตี" / "ไม่มีการทอย"
- บรรทัดถัดไปบอกผลเมื่อพลาดหรือผ่าน ความเสียหายและชนิด สภาวะที่ติด ระยะเวลา
- ใส่เรื่องที่ GM มักพลาด เช่น ต้องใช้สมาธิ (Concentration), เซฟซ้ำทุกจบเทิร์น, ได้ผลเฉพาะบางประเภท, ร่ายแบบพิธี (ritual) ได้, ใช้วัตถุดิบที่มีราคาหรือถูกใช้หมด
- ใช้ข้อมูลใน `facts` (activities: attack/save/damage/onSave, duration, properties เช่น concentration, ritual) ประกอบ แต่ข้อความคาถาคือหลัก ถ้าขัดกันให้เชื่อข้อความคาถา
- ห้ามเพิ่มกฎที่ไม่มีในคาถา
- ตัวย่อความสามารถใช้ STR DEX CON INT WIS CHA

## desc: คำอธิบายเต็ม
- แปลครบทุกประโยค ไม่ตัดทอน ไม่เพิ่มความเห็น
- คงโครงสร้าง HTML เดิมไว้ (`<p>`, `<ul><li>`, `<table>`, `<strong>`, `<em>`) จำนวนแท็กเปิดและปิดต้องตรงกัน
- **enricher ต้องคงไว้ตรงตัวทุกอัน** เช่น `&amp;Reference[prone]`, `&amp;reference[blinded apply=false]`, `@UUID[Compendium.dnd5e....]{label}`, `[[/r 1d6]]`, `[[/damage ...]]` ส่วนในวงเล็บเหลี่ยมห้ามแก้แม้แต่ตัวเดียว ส่วน `{label}` หลัง @UUID แปลเป็นไทยได้ และห้ามเพิ่ม enricher ใหม่
- หัวข้อ `<strong>Higher Levels.</strong>` / `At Higher Levels.` ให้แปลเป็น `<strong>ร่ายด้วยช่องคาถาระดับสูงขึ้น</strong>`
- ประโยคเพิ่มความแรงของ cantrip แปลว่า "ความเสียหายเพิ่ม 1d10 เมื่อถึงเลเวล 5 (2d10), ..."

## คำศัพท์ (ให้ตรงกันทุกคาถา)
คงไว้เป็นอังกฤษ: ชื่อสภาวะ (blinded, charmed, frightened, prone ฯลฯ), advantage, disadvantage, AC, HP, DC, initiative, Concentration, resistance, immune/immunity, vulnerability, Bonus Action, ชนิดความเสียหาย (fire, cold, force, thunder, radiant, necrotic, psychic, poison, acid, lightning, bludgeoning, piercing, slashing) ประเภทสิ่งมีชีวิต (humanoid, undead, fiend, celestial, fey, beast, construct, elemental, aberration, dragon, giant, monstrosity, ooze, plant) และขนาด (Tiny, Small, Medium, Large, Huge, Gargantuan)

แปลเป็นไทย:
- spell attack → การโจมตีเวท / ทอยโจมตีเวทระยะไกล / ระยะประชิด
- saving throw → ทอยเซฟ (เช่น ทอยเซฟ Wisdom)
- ability check → เช็กความสามารถ
- action / reaction → แอคชัน / รีแอคชัน
- hit points → HP
- spell slot → ช่องคาถา, cantrip → cantrip
- caster / you → ผู้ร่าย
- creature → สิ่งมีชีวิต (หรือ "ตัว" ในบรรทัดสรุป)
- target → เป้า
- range → ระยะ, within range → ในระยะ
- duration → ระยะเวลา, until the spell ends → จนคาถาจบ
- difficult terrain → พื้นที่เดินยาก (ถ้าอยู่ใน &Reference ให้คงตัว enricher ไว้)
- cone / cube / sphere / cylinder / line → กรวย / ลูกบาศก์ / ทรงกลม / ทรงกระบอก / เส้นตรง
- feet → ฟุต, pound → ปอนด์, gp → gp
- long rest / short rest → พักยาว / พักสั้น
- spellcasting ability modifier → ค่าปรับความสามารถร่ายเวท
- dispel / dismiss → สลาย / ยกเลิก

## สไตล์
- ภาษาไทยธรรมดาแบบที่คนเล่นเกมพูดกัน ประโยคสั้น ชัด
- ห้ามใช้ขีดยาว (—) ใช้ช่องว่างหรือขึ้นประโยคใหม่แทน
- ตัวเลขใช้เลขอารบิก
- ใช้ "ผู้ร่าย" แทน "คุณ" ใน desc

---

# ส่วนเพิ่ม: สกิลคลาส เผ่า ภูมิหลัง feat ไอเทม มอนสเตอร์ (ไฟล์ work/in/<group>_N.json)

input เป็น array ของ `{key, name, type, pack, desc}` (ถ้า `type` เป็น `spell` จะมี `facts` ด้วย)
ผลลัพธ์เป็น JSON object เดียว key คือ `key` (hash) ค่าคือ:
- ทั่วไป: `{"desc": "<HTML ภาษาไทย>"}`
- ถ้า `type` = `spell` (คาถาฉบับ 2024): `{"th": "...", "gm": ["..."], "desc": "..."}` เหมือนส่วนคาถาด้านบน ข้อความ 2024 ใช้กฎปี 2024 อย่าเอากฎ 2014 มาปน
ตรวจด้วย `python -I tools/check_text.py work/in/<file> work/out/<file>`

กฎเพิ่มเติม
- ผู้อ่านคือผู้เล่นใหม่ ต้องอ่านแล้วเข้าใจว่าสกิลทำอะไร ใช้เมื่อไร ใช้ได้กี่ครั้ง ฟื้นตอนไหน
- **ชื่อเฉพาะคงเป็นอังกฤษ** เพราะบนชีตตัวละครชื่อเป็นอังกฤษ: ชื่อสกิล/feature (Arcane Recovery, Sneak Attack, Rage), ชื่อคาถา, ชื่อไอเทม, ชื่อคลาส/ซับคลาส/เผ่า, ชื่อ skill (Perception, Stealth), ชื่อ ability (Strength) ส่วนคำบรรยายรอบ ๆ เป็นไทยทั้งหมด
- ตาราง (เช่นตารางเลเวลของคลาส) แปลหัวตาราง คงตัวเลขและลำดับแถว/คอลัมน์ไว้ จำนวน `<tr>` `<td>` `<th>` ต้องเท่าเดิม
- `<section class="secret">`, `<div>`, `<h3>`, `<h4>`, `<blockquote>` และ attribute ต่าง ๆ คงไว้ตรงตัว แปลแค่ข้อความข้างใน
- ใช้ "คุณ" ได้ในสกิลของผู้เล่น ถ้าต้นฉบับใช้ "you" และอ่านเป็นธรรมชาติกว่า (ในคาถายังใช้ "ผู้ร่าย")
- ไอเทม: แปลคุณสมบัติและวิธีใช้ คงตัวเลข ราคา น้ำหนัก ลูกเต๋า; "attunement" → "ต้องผูกพัน (attunement)" ครั้งแรก แล้วใช้ attunement
- มอนสเตอร์ ใช้แบบฟอร์มนี้ให้ตรงกันทุกตัว:
  - `Melee Weapon Attack: +4 to hit, reach 5 ft., one target. Hit: 5 (1d6 + 2) slashing damage.` → `โจมตีอาวุธระยะประชิด: +4 ระยะเอื้อม 5 ฟุต เป้า 1 ตัว ถ้าโดน: 5 (1d6 + 2) ความเสียหาย slashing`
  - `Ranged Weapon Attack: +4 to hit, range 80/320 ft.` → `โจมตีอาวุธระยะไกล: +4 ระยะ 80/320 ฟุต`
  - 2024: `Melee Attack Roll: +4, reach 5 ft. Hit: ...` → `ทอยโจมตีระยะประชิด: +4 ระยะเอื้อม 5 ฟุต ถ้าโดน: ...`; `Dexterity Saving Throw: DC 13, each creature in ... Failure: ... Success: ...` → `ทอยเซฟ Dexterity: DC 13 ... ล้มเหลว: ... สำเร็จ: ...`
  - `(Recharge 5–6)`, `(3/Day)`, `Legendary Resistance`, `Multiattack` ฯลฯ ถ้าเป็นชื่อท่าให้คงอังกฤษ ในประโยคแปลได้ เช่น "ใช้ได้ 3 ครั้งต่อวัน"
  - ตัวเลขในข้อความแบบ `[[/damage ...]]` หรือ `[[lookup ...]]` คงไว้ตรงตัว

# ส่วนเพิ่ม: หน้าตาระบบ (UI) (ไฟล์ work/in/ui_N.json)

input เป็น array ของ `{key, path, en}` ผลลัพธ์เป็น object `{ "<key>": "<ข้อความไทย>" }` ครบทุก key
ตรวจด้วย `python -I tools/check_ui.py work/in/ui_N.json work/out/ui_N.json`
- ใช้ `path` เป็นบริบทว่าข้อความอยู่ตรงไหน (ปุ่ม หัวข้อ คำอธิบายการตั้งค่า)
- **ต้องคง placeholder และแท็กตรงตัว**: `{name}`, `{number}`, `%s`, `<strong>`, `@UUID[...]` ฯลฯ ลำดับในประโยคย้ายได้
- สั้นแบบปุ่มและป้ายบนชีต ไม่ยาวกว่าต้นฉบับมาก
- คงอังกฤษ: ตัวย่อ (STR, DEX, AC, HP, DC, CR, XP, ft, lb, gp), ชื่อ ability (Strength ...), ชื่อ skill (Acrobatics ...), ชื่อสภาวะ, ชนิดความเสียหาย, ประเภทสิ่งมีชีวิต, ขนาด, โรงเรียนเวท (Evocation ...), Initiative, Concentration, Advantage/Disadvantage, Hit Dice, Inspiration, ชื่อคลาส
- แปล: Short Rest → พักสั้น, Long Rest → พักยาว, Spell Slot → ช่องคาถา, Proficiency Bonus → โบนัสความชำนาญ, Proficient → ชำนาญ, Saving Throw → ทอยเซฟ, Ability Check → เช็กความสามารถ, Attack → โจมตี, Damage → ความเสียหาย, Healing → ฟื้นฟู, Inventory → ไอเทม, Features → ความสามารถ, Spells → คาถา, Biography → ประวัติ, Speed → ความเร็ว, Level → เลเวล, Uses → จำนวนครั้ง, Recovery → การฟื้น, Equipped → สวมใส่, Prepared → เตรียมแล้ว, Action → แอคชัน, Bonus Action → Bonus Action, Reaction → รีแอคชัน, Settings → ตั้งค่า, Configure → ตั้งค่า, Delete → ลบ, Create → สร้าง
- ข้อความว่าง ("") ให้คงเป็น "" ได้

## หมายเหตุสำคัญ
- ป้ายลิงก์ `{...}` ที่เป็นชื่อสกิล คาถา ไอเทม ให้คงเป็นชื่ออังกฤษล้วน **ห้ามเติมคำแปลไทยในวงเล็บ** เช่น `{Rage (โกรธคลั่ง)}` ตัวตรวจไม่นับป้ายลิงก์แล้ว ไม่ต้องดันให้ผ่าน
- ถ้าตัวตรวจยังขึ้น looks untranslated ทั้งที่แปลครบแล้ว (ข้อความเป็นชื่อเฉพาะเกือบทั้งหมด) ให้ปล่อยไว้แล้วแจ้งในรายงาน ห้ามเติมคำเพื่อให้ผ่าน
- บรรทัดประเภท/ความหายากของไอเทม (เช่น `Wondrous item, rare (requires attunement)`) ให้คงประเภทและความหายากเป็นอังกฤษ แปลแค่ส่วนเงื่อนไข เช่น `Wondrous item, rare (ต้อง attunement)`, `(ต้อง attunement กับ wizard)`
- ทำงานเฉพาะในโฟลเดอร์ tmp ของตัวเอง ห้ามใช้ scratchpad ร่วม เพราะมี agent อื่นทำงานพร้อมกัน
- Spellcasting ของมอนสเตอร์: At Will → "ร่ายได้ไม่จำกัด:", N/Day Each → "วันละ N ครั้ง ต่อคาถา:", N/Day → "วันละ N ครั้ง:", "(level N version)" → "(ฉบับระดับ N)", spell save DC → "DC เซฟคาถา"
- ศัพท์เกม Emanation, Bloodied, Heavily Obscured, Lightly Obscured คงเป็นอังกฤษ

# ส่วนเพิ่ม: หน้าตา Foundry core (ไฟล์ work/in/core_N.json)
รูปแบบและวิธีตรวจเหมือน UI ของ dnd5e ข้างบน ตรวจด้วย `python -I tools/check_ui.py work/in/core_N.json work/out/core_N.json`
- ศัพท์ Foundry: Actor → ตัวละคร, Item → ไอเทม, Scene → ฉาก, Journal / Journal Entry → บันทึก, Compendium → Compendium, Macro → มาโคร, Playlist → เพลย์ลิสต์, Roll Table → ตารางสุ่ม, Token → โทเค็น, Combat Encounter → การต่อสู้, Combatant → ผู้ร่วมต่อสู้, Turn → เทิร์น, Round → รอบ, Chat → แชท, Folder → โฟลเดอร์, Module → โมดูล, Game Settings → ตั้งค่าเกม, Gamemaster → Gamemaster, Player → ผู้เล่น, Canvas → แผนที่, Tile → ไทล์, Wall → กำแพง, Light → แสง, Sound → เสียง, Drawing → ภาพวาด, Region → พื้นที่, Ownership → สิทธิ์, Sheet → ชีต, Sidebar → แถบข้าง, Hotbar → แถบลัด
- คงอังกฤษ: ชื่อผลิตภัณฑ์ (Foundry Virtual Tabletop), ชื่อปุ่มคีย์บอร์ด (Ctrl, Shift, Alt), ชื่อรูปแบบไฟล์ (JSON, PNG, WebP), หน่วย (px, ms)
- ข้อความ error/คำเตือนแปลให้ชัด สั้น อ่านเข้าใจได้

# ส่วนเพิ่ม: หน้ากฎ (ไฟล์ work/in/rules_N.json)

ข้อความในชุดนี้คือหน้ากฎที่ขึ้นเป็น tooltip ตอนชี้เมาส์ เช่น Perception, Dexterity, Advantage, Concentration และหน้าอธิบายกฎสั้น ๆ ของ 2014
- ใช้รูปแบบเดียวกับส่วนสกิลคลาส: `{"<key>": {"desc": "<HTML ไทย>"}}` ไม่ต้องมี th/gm
- แปลให้ผู้เล่นใหม่อ่านเข้าใจง่าย ชื่อศัพท์เกม (ชื่อสกิล ค่าสถานะ สภาวะ แอคชัน) คงอังกฤษตามตารางคำศัพท์
- ป้าย `<strong>Examples:</strong>` แปลเป็น `<strong>ตัวอย่าง:</strong>`
- ตารางยาว ๆ คงโครงตาราง แปลหัวคอลัมน์และข้อความบรรยาย ชื่อของ/ราคา/ตัวเลขคงเดิม

# ส่วนเพิ่ม: ชื่อปุ่มแอคชัน (ไฟล์ work/in/act_N.json) และข้อความการ์ดแชท (work/in/flav_1.json)

ชื่อปุ่มแอคชันคือป้ายบนปุ่มที่ผู้เล่นกดเลือกว่าจะทำอะไร (เช่น ไอเทม Rope มีปุ่ม Tie Knot / Burst Rope / Escape Check) และขึ้นใต้ชื่อสกิลบนการ์ดแชท
input เป็น array ของ `{en, types, items, pack}`: `types` คือชนิดแอคชันใน dnd5e (attack, save, check, damage, heal, utility, summon, enchant, cast, forward) `items` คือชื่อไอเทม/สกิลที่มีปุ่มนี้ ใช้เป็นบริบท
ผลลัพธ์: JSON object เดียว `{"<en>": "<ไทย> (<en>)"}` ครบทุก key
- รูปแบบต้องเป็น `ไทย (English เดิมตรงตัว)` เช่น `"Tie Knot": "ผูกปม (Tie Knot)"`, `"Regain Spell Slot": "แลก Sorcery Point เป็นช่องคาถา (Regain Spell Slot)"`
- ภาษาไทยส่วนหน้าต้องสั้นและบอกว่ากดแล้วเกิดอะไร (ไม่เกินราว 6 คำ) ผู้เล่นใหม่อ่านแล้วรู้ว่าปุ่มไหนทำอะไร ดูบริบทจาก `items` และ `types` ประกอบ
- ชื่อคาถาใช้ชื่อไทยจาก work/spellnames.tsv ให้ตรงกัน เช่น `"Fireball": "ลูกไฟ (Fireball)"`, `"Cast": "ร่ายคาถา (Cast)"`
- คำมาตรฐาน: Save → เซฟ / ให้เป้าทอยเซฟ, Check → เช็ก, Damage → ความเสียหาย, Heal → ฟื้น HP, Attack → โจมตี, Summon → อัญเชิญ, Recharge → ชาร์จ, Use → ใช้
- ชื่อสภาวะ ค่าสถานะ สกิล ชนิดความเสียหาย ในส่วนไทยคงอังกฤษตามตารางคำศัพท์ เช่น `"Grappled: Damage": "ความเสียหายขณะ Grappled (Grappled: Damage)"`
- คงอังกฤษล้วน (ค่าเท่ากับ key) ได้เฉพาะชื่อที่ไม่มีความหมายให้แปลจริง ๆ เช่นตัวย่อหรือตัวเลขล้วน ให้น้อยที่สุด
- ห้ามมี HTML ในชื่อปุ่ม
ตรวจด้วย `python -I tools/check_act.py work/in/act_N.json work/out/act_N.json`

flav_1: ข้อความสั้นบนการ์ดแชท ผลลัพธ์ `{"<en>": "<ไทย>"}` แปลเป็นไทยทั้งประโยค (ไม่ต้องวงเล็บอังกฤษ) คง `&Reference[...]`, `[[...]]`, `@UUID[...]{...}`, `<em>` ไว้ตรงตัว

# ส่วนเพิ่ม: ชื่อไทยสำหรับ tooltip (ไฟล์ work/in/names_N.json)

ชื่อบนชีตยังเป็นอังกฤษ แต่ชี้เมาส์แล้วจะขึ้นชื่อไทยนี้ ผู้อ่านคือผู้เล่นที่อ่านอังกฤษไม่ได้เลย
input: `{en, type, pack, hint}` (`hint` คือต้นคำอธิบาย ใช้ดูบริบท) ผลลัพธ์ `{"<en>": "<ชื่อไทย>"}` ครบทุก key
- ไทยล้วน ห้ามมีอังกฤษปน (ยกเว้นตัวเลข เครื่องหมาย +1 และตัวย่อ AC/HP/DC) ห้ามคัดลอกชื่ออังกฤษซ้ำ
- แปลตามความหมาย สั้น อ่านแล้วรู้ว่าคืออะไร เช่น `Longsword` → ดาบยาว, `Bag of Holding` → ถุงจุของไร้ก้น, `Sneak Attack` → ลอบโจมตี, `Owlbear` → หมีนกฮูก, `Adult Red Dragon` → มังกรแดงวัยผู้ใหญ่
- ชื่อคาถาใช้ตาม work/spellnames.tsv, `Potion of Healing` → ยาฟื้นพลัง, `Spell Scroll, 1st Level` → ม้วนคาถา ระดับ 1
- ชื่อเฉพาะที่ไม่มีความหมาย (ชื่อคน ชื่อสัตว์ประหลาดจากตำนาน เช่น Aboleth, Bigby) ให้ทับศัพท์เป็นอักษรไทย เช่น อะโบเลธ
- ตัวที่ชื่อมีวงเล็บ เช่น `Breath Weapon (Fire)` → อาวุธลมหายใจ (ไฟ)

uix_1 (คำ UI ของ dnd5e ที่ยังเป็นอังกฤษ): input `{en: <key>, text: <อังกฤษ>}` ผลลัพธ์ `{"<key>": "<ไทย>"}` แปลแบบคำบนปุ่ม/หัวข้อ สั้น คง `{placeholder}` และ `%s` ไว้ตรงตัว ภาษา (Elvish) → ภาษาเอลฟ์, ชื่อเดือนในปฏิทินทับศัพท์หรือแปลตามความหมาย
ตรวจด้วย `python -I tools/check_names.py work/in/<file> work/out/<file>`

# ส่วนเพิ่ม: ข้อความฝั่ง GM (ไฟล์ work/in/gm_N.json)

ผู้อ่านคือ GM และผู้เล่นที่อ่านอังกฤษแทบไม่ได้ อ่านออกแค่ชื่อสกิล ข้อความชุดนี้คือ คำอธิบายเอฟเฟกต์ (Active Effect) ประวัติมอนสเตอร์ (biography) ตารางสุ่มและผลของตาราง (tables, tables.results) และบทหนังสือกฎยาว ๆ (journal text)
- ใช้รูปแบบเดียวกับส่วนสกิลคลาส: `{"<key>": {"desc": "<HTML ไทย>"}}` (แม้ `type` จะเป็นอะไรก็ตาม ไม่ต้องมี th/gm)
- ประโยคเป็นไทยทั้งหมด ชื่อเฉพาะ (คาถา ไอเทม สกิล ค่าสถานะ สภาวะ มอนสเตอร์) คงอังกฤษตามตารางคำศัพท์ เพราะโมดูลจะแสดงคำแปลตอนชี้เมาส์
- ตารางในบทหนังสือ: คงโครงตาราง แปลหัวคอลัมน์และข้อความบรรยาย ชื่อของ/ตัวเลข/ราคาคงเดิม
- ผลตารางสุ่มที่เป็นข้อความสั้น ให้แปลเป็นประโยคไทยสั้น ๆ
