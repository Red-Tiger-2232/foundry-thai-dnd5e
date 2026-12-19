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
