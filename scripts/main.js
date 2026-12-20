// Thai translations for dnd5e SRD content.
// Swaps descriptions in memory only (prepareBaseData); nothing is written to the world,
// so turning the module off brings the English text back.
import DATA from "./data.mjs";

const MODULE_ID = "thai-dnd5e";
const SPELL_PACK = "dnd5e.spells";
const RULE_PACKS = new Set(["dnd5e.rules", "dnd5e.content24"]);

let showGmBox = true;
const spellsByIdentifier = new Map(
  Object.entries(DATA.spells).map(([id, s]) => [s.identifier, id])
);

function escapeHTML(text) {
  return String(text).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
}

/** Pack id of the SRD 2014 spell this item came from, or null. */
function spellSourceId(item) {
  if ( item.pack === SPELL_PACK ) return item.id;
  const source = item._stats?.compendiumSource ?? item.flags?.core?.sourceId;
  const match = source?.match(/^Compendium\.dnd5e\.spells\.(?:Item\.)?([A-Za-z0-9]{16})$/);
  if ( match ) return match[1];
  if ( source?.startsWith("Compendium.") ) return null; // from another pack (e.g. 2024 spells)
  // Hand-made or imported copies: trust the identifier only for 2014 rules.
  const rules = item.system?.source?.rules;
  if ( rules && rules !== "2014" ) return null;
  return spellsByIdentifier.get(item.system?.identifier) ?? null;
}

/** cyrb53 over UTF-16 code units; tools/texthash.py must give the same result. */
function textHash(str) {
  let h1 = 0xdeadbeef, h2 = 0x41c6ce57;
  for ( let i = 0; i < str.length; i++ ) {
    const ch = str.charCodeAt(i);
    h1 = Math.imul(h1 ^ ch, 2654435761);
    h2 = Math.imul(h2 ^ ch, 1597334677);
  }
  h1 = Math.imul(h1 ^ (h1 >>> 16), 2246822507) ^ Math.imul(h2 ^ (h2 >>> 13), 3266489909);
  h2 = Math.imul(h2 ^ (h2 >>> 16), 2246822507) ^ Math.imul(h1 ^ (h1 >>> 13), 3266489909);
  return (4294967296 * (2097151 & h2) + (h1 >>> 0)).toString(16);
}

const hashCache = new Map();
/** Thai entry for an English description, matched by the hash of its exact text. */
function textEntry(english) {
  if ( !english ) return null;
  let h = hashCache.get(english);
  if ( h === undefined ) {
    h = textHash(english.trim());
    if ( hashCache.size > 20000 ) hashCache.clear();
    hashCache.set(english, h);
  }
  return DATA.texts[h] ?? null;
}

function spellHTML(entry, enName) {
  let box = "";
  if ( showGmBox && entry.gm?.length ) {
    const lines = entry.gm.map(l => `<li>${escapeHTML(l)}</li>`).join("");
    box = `<div class="thai-dnd5e-gm"><p class="thai-dnd5e-gm-title">${escapeHTML(showThaiNames || !enName ? entry.th : enName)}`
      + ` <span>· ใครทอยอะไร</span></p><ul>${lines}</ul></div>`;
  }
  return `<div class="thai-dnd5e" lang="th">${box}${entry.desc}</div>`;
}

// Activity button labels ("Tie Knot" -> "ผูกปม (Tie Knot)") and their short chat-card lines.
function translateActivities(item) {
  const activities = item.system?.activities;
  if ( !activities?.size ) return;
  for ( const activity of activities ) {
    const name = DATA.activities?.names?.[activity.name];
    if ( name ) activity.name = name;
    const flavor = activity.description?.chatFlavor;
    const th = flavor && DATA.activities?.flavors?.[flavor.trim()];
    if ( th ) activity.description.chatFlavor = th;
  }
}

// Short texts outside the description (spell materials, conditions, hints...), matched by exact English.
function swapField(obj, key) {
  const v = obj?.[key];
  if ( typeof v === "string" && v ) { const th = DATA.fields?.[v] ?? DATA.fields?.[v.trim()]; if ( th ) obj[key] = th; }
}
function translateFields(item) {
  const sys = item.system;
  if ( !sys || !DATA.fields ) return;
  swapField(sys.materials, "value"); swapField(sys, "requirements");
  swapField(sys.unidentified, "name"); swapField(sys.unidentified, "description");
  swapField(sys.description, "chat");
  swapField(sys.target?.affects, "special"); swapField(sys.activation, "condition");
  swapField(sys.range, "special"); swapField(sys.duration, "special");
  for ( const a of sys.activities ?? [] ) {
    swapField(a.activation, "condition"); swapField(a.target?.affects, "special");
    swapField(a.description, "chatFlavor"); swapField(a.roll, "name");
    swapField(a.range, "special"); swapField(a.duration, "special");
    for ( const pr of a.profiles ?? [] ) swapField(pr, "name");
  }
  const adv = sys.advancement;
  for ( const a of (Array.isArray(adv) ? adv : Object.values(adv ?? {})) ) {
    swapField(a, "hint"); swapField(a, "title");
  }
}

function translateItem(item) {
  if ( item.getFlag?.(MODULE_ID, "keepEnglish") ) return;
  translateActivities(item);
  translateFields(item);
  const description = item.system?.description;
  if ( !description?.value ) return;
  let entry = null;
  if ( item.type === "spell" ) {
    const id = spellSourceId(item);
    entry = id && DATA.spells[id];
  }
  entry ||= textEntry(description.value);
  // Imported copies (D&D Beyond importer, Plutonium, hand-made) have different English text: match by name.
  if ( !entry && !/[\u0E00-\u0E7F]/.test(description.value) ) {
    entry = entryByName(item);
    // Imported weapons carry the proficiency/mastery boilerplate: keep it (in Thai) after the matched text.
    const extra = item.type === "weapon" ? weaponTextThai(description.value) : null;
    if ( extra && extra !== description.value ) {
      const kept = !entry ? statBlockThai(extra) : extra.replace(/<p[^>]*>(?:(?![\u0E00-\u0E7F])[\s\S])*?<\/p>/g, "");   // drop paragraphs still in English
      entry = { ...(entry ?? { th: item.name, gm: [] }), desc: (entry?.desc ?? "") + kept };
    }
  }
  if ( entry ) description.value = spellHTML(entry, item.name);
  else {
    // No Thai text for this one (imported monster, book content): translate the stat-block phrases.
    description.value = statBlockThai(weaponTextThai(description.value));
    if ( description.chat ) description.chat = statBlockThai(description.chat);
  }
}

const DAMAGE_TH = { acid: "กรด", bludgeoning: "ทุบ", cold: "เย็น", fire: "ไฟ", force: "พลังเวท", lightning: "สายฟ้า",
  necrotic: "พลังมรณะ", piercing: "แทง", poison: "พิษ", psychic: "จิต", radiant: "แสงศักดิ์สิทธิ์", slashing: "ฟัน",
  thunder: "เสียงฟ้าร้อง" };
const DMG = Object.keys(DAMAGE_TH).join("|");
const ABIL = "Strength|Dexterity|Constitution|Intelligence|Wisdom|Charisma";
const dmgTh = t => `${t} (${DAMAGE_TH[t.toLowerCase()]})`;
// "23 (3d10 + 7)" or "23 ([[/damage 3d10+7]])"
const AMOUNT = String.raw`(\d+ \((?:[^()]|\([^()]*\))*\))`;
const STAT_RULES = [
  [/Melee or Ranged Weapon Attack:/g, "โจมตีอาวุธระยะประชิดหรือระยะไกล:"],
  [/Melee Weapon Attack:/g, "โจมตีอาวุธระยะประชิด:"], [/Ranged Weapon Attack:/g, "โจมตีอาวุธระยะไกล:"],
  [/Melee Spell Attack:/g, "โจมตีเวทระยะประชิด:"], [/Ranged Spell Attack:/g, "โจมตีเวทระยะไกล:"],
  [/Melee or Ranged Attack Roll:/g, "ทอยโจมตีระยะประชิดหรือระยะไกล:"],
  [/Melee Attack Roll:/g, "ทอยโจมตีระยะประชิด:"], [/Ranged Attack Roll:/g, "ทอยโจมตีระยะไกล:"],
  [/ to hit\b/g, " ทอยโจมตี"],
  [/\breach (\d+) ft\.?/g, "ระยะเอื้อม $1 ฟุต"],
  [/\brange (\d+)\/(\d+) ft\.?/g, "ระยะ $1/$2 ฟุต"], [/\brange (\d+) ft\.?/g, "ระยะ $1 ฟุต"],
  [/\bone target\b/g, "เป้าหมาย 1 ตัว"], [/\bone creature\b/g, "สิ่งมีชีวิต 1 ตัว"],
  [/\bHit or Miss:/g, "โดนหรือพลาด:"], [/\bHit:/g, "โดน:"], [/\bMiss:/g, "พลาด:"],
  [new RegExp(`${AMOUNT} (${DMG}) damage`, "gi"), (m, amt, t) => `ความเสียหาย ${dmgTh(t)} ${amt}`],
  [new RegExp(`\\b(${DMG}) damage`, "gi"), (m, t) => `ความเสียหาย ${dmgTh(t)}`],
  [/\bplus (?=ความเสียหาย)/g, "บวก"],
  [new RegExp(`\\bmust (?:make|succeed on) an? DC (\\d+) (${ABIL}) saving throw`, "g"), "ต้องทอยเซฟ $2 DC $1"],
  [new RegExp(`\\bDC (\\d+) (${ABIL}) saving throw`, "g"), "ทอยเซฟ $2 DC $1"],
  [new RegExp(`(${ABIL}) Saving Throw: DC (\\d+)`, "g"), "ทอยเซฟ $1: DC $2"],
  [/\bFailure:/g, "ล้มเหลว:"], [/\bSuccess:/g, "สำเร็จ:"]
];
// Weapon boilerplate that importers (D&D Beyond, Plutonium) put in otherwise empty weapon descriptions:
// the proficiency sentence, the mastery intro and the mastery property paragraph (2024 rules).
const MASTERY_TH = {
  Cleave: "ถ้าคุณโจมตีโดนสิ่งมีชีวิตด้วยการทอยโจมตีระยะประชิดด้วยอาวุธนี้ คุณทอยโจมตีระยะประชิดด้วยอาวุธนี้ใส่สิ่งมีชีวิตตัวที่สองได้ โดยตัวที่สองต้องอยู่ห่างตัวแรกไม่เกิน 5 ฟุตและอยู่ในระยะเอื้อมของคุณ ถ้าโดน ตัวที่สองรับความเสียหายของอาวุธ แต่ไม่ต้องบวกค่าปรับความสามารถของคุณ เว้นแต่ค่าปรับนั้นติดลบ คุณโจมตีเพิ่มแบบนี้ได้ 1 ครั้งต่อเทิร์น",
  Graze: "ถ้าการทอยโจมตีด้วยอาวุธนี้พลาดสิ่งมีชีวิตตัวหนึ่ง คุณสร้างความเสียหายใส่สิ่งมีชีวิตนั้นได้เท่ากับค่าปรับความสามารถที่คุณใช้ทอยโจมตี ความเสียหายนี้เป็นชนิดเดียวกับของอาวุธ และเพิ่มได้ด้วยการเพิ่มค่าปรับความสามารถเท่านั้น",
  Nick: "เมื่อคุณทำการโจมตีเพิ่มจากคุณสมบัติ Light คุณทำการโจมตีนั้นเป็นส่วนหนึ่งของแอคชัน Attack แทนการใช้ Bonus Action ได้ คุณทำการโจมตีเพิ่มนี้ได้แค่ 1 ครั้งต่อเทิร์น",
  Push: "ถ้าคุณโจมตีโดนสิ่งมีชีวิตด้วยอาวุธนี้ คุณผลักสิ่งมีชีวิตนั้นออกไปตรง ๆ จากตัวคุณได้ไกลสุด 10 ฟุต ถ้ามันมีขนาด Large หรือเล็กกว่า",
  Sap: "ถ้าคุณโจมตีโดนสิ่งมีชีวิตด้วยอาวุธนี้ สิ่งมีชีวิตนั้นจะติด Disadvantage กับการทอยโจมตีครั้งถัดไปของมัน ที่ทำก่อนถึงต้นเทิร์นถัดไปของคุณ",
  Slow: "ถ้าคุณโจมตีโดนสิ่งมีชีวิตด้วยอาวุธนี้และทำความเสียหายได้ คุณลดความเร็ว (Speed) ของมันลง 10 ฟุตได้จนถึงต้นเทิร์นถัดไปของคุณ ถ้าสิ่งมีชีวิตโดนอาวุธที่มีคุณสมบัตินี้หลายครั้ง ความเร็วจะลดรวมกันไม่เกิน 10 ฟุต",
  Topple: "ถ้าคุณโจมตีโดนสิ่งมีชีวิตด้วยอาวุธนี้ คุณบังคับให้มันทอยเซฟ Constitution ได้ (DC เท่ากับ 8 + ค่าปรับความสามารถที่ใช้ทอยโจมตี + โบนัสความชำนาญของคุณ) ถ้าเซฟล้มเหลว มันจะติดสภาวะ Prone",
  Vex: "ถ้าคุณโจมตีโดนสิ่งมีชีวิตด้วยอาวุธนี้และทำความเสียหายได้ คุณจะได้ Advantage กับการทอยโจมตีครั้งถัดไปใส่สิ่งมีชีวิตนั้น ที่ทำก่อนจบเทิร์นถัดไปของคุณ"
};
const MASTERY_RE = new RegExp(`^\\s*(${Object.keys(MASTERY_TH).join("|")})\\s*\\.\\s*(?:If|When)\\b`, "i");
const plainText = html => html.replace(/@\w+\[[^\]]*\](?:\{([^}]*)\})?/g, (m, l) => l ?? "")
  .replace(/\[\[[^\]]*\]\](?:\{([^}]*)\})?/g, (m, l) => l ?? "").replace(/<[^>]+>/g, "").replace(/&nbsp;/g, " ");
function weaponTextThai(html) {
  if ( !html || !/allows you to add your proficiency bonus|mastery propert|\b(?:If you hit|If your attack roll|When you make the extra attack)/i.test(html) ) return html;
  html = html.replace(/Proficiency with (?:an? |the )?(.+?) allows you to add your proficiency bonus to the attack roll for any attack you make with (?:it|them)\.?/gi,
    "ถ้าคุณมีความชำนาญ (proficiency) กับ $1 จะบวกโบนัสความชำนาญเข้ากับการทอยโจมตีทุกครั้งที่โจมตีด้วยอาวุธนี้");
  html = html.replace(/This weapon has the following mastery propert(?:y|ies)\.\s*To use (?:this|these) propert(?:y|ies), you must have a feature that lets you use (?:it|them)\.?/gi,
    "อาวุธนี้มีคุณสมบัติ Mastery ต่อไปนี้ คุณต้องมีความสามารถที่ให้ใช้ Weapon Mastery ได้ จึงจะใช้คุณสมบัตินี้ได้");
  return html.replace(/(<p[^>]*>)([\s\S]*?)(<\/p>)/g, (m, open, inner, close) => {
    const k = plainText(inner).match(MASTERY_RE)?.[1];
    if ( !k ) return m;
    const key = Object.keys(MASTERY_TH).find(x => x.toLowerCase() === k.toLowerCase());
    const at = inner.search(/\b(?:If you|If your|When you)\b/);
    return at < 0 ? m : `${open}${inner.slice(0, at)}${MASTERY_TH[key]}${close}`;
  });
}

function statBlockThai(html) {
  if ( !html || !/to hit|Attack Roll:|saving throw|Saving Throw:| damage\b/.test(html) ) return html;
  // Only touch text, not tags or enricher brackets.
  return html.replace(/(^|>)([^<]+)/g, (m, open, text) => {
    let t = text;
    for ( const [re, to] of STAT_RULES ) t = t.replace(re, to);
    return open + t;
  });
}

let byNameOnly = null;
function entryByName(item) {
  const name = (item.name ?? "").replace(/ \(Legacy\)$/, "").trim();
  if ( !name ) return null;
  let slot = DATA.byname?.[`${item.type}|${name}`];
  if ( !slot ) {
    if ( !byNameOnly ) {
      byNameOnly = new Map();
      for ( const [k, v] of Object.entries(DATA.byname ?? {}) ) {
        const n = k.slice(k.indexOf("|") + 1);
        byNameOnly.set(n, byNameOnly.has(n) ? null : v);   // null = same name in several types
      }
    }
    if ( item.type === "spell" ) return null;
    slot = byNameOnly.get(name);
    if ( !slot ) return null;
  }
  const rules = item.system?.source?.rules === "2024" ? "2024" : "2014";
  const ref = slot[rules] ?? slot[rules === "2024" ? "2014" : "2024"];
  if ( !ref ) return null;
  return ref.startsWith("s:") ? DATA.spells[ref.slice(2)] ?? null : DATA.texts[ref.slice(2)] ?? null;
}

function meaningHTML(name) {
  const m = DATA.meanings[name];
  return m ? `<p class="thai-dnd5e-meaning"><strong>แปลว่า</strong> ${escapeHTML(m)}</p>` : "";
}

function translatePage(page) {
  if ( !RULE_PACKS.has(page.parent?.pack) || !page.text ) return;
  const current = page.text.content ?? "";
  if ( current.startsWith('<div class="thai-dnd5e"') ) return;
  const html = DATA.conditions[page.id] ?? textEntry(current)?.desc;
  const meaning = page.type === "rule" ? meaningHTML(page.name) : "";
  if ( html || meaning ) page.text.content = `<div class="thai-dnd5e" lang="th">${meaning}${html ?? current}</div>`;
}

// ---- Display layer: Thai for English words left inside Thai text, Thai names on hover ----
let wordRE = null, wordMap = null;
// Player characters keep their own names (Randal stays Randal); monsters get Thai names.
const PCS = new Set(DATA.pcs ?? []);
function buildWords() {
  for ( const a of game.actors ?? [] ) if ( a.type === "character" ) PCS.add(a.name);
  wordMap = new Map();
  for ( const [en, th] of Object.entries(DATA.names ?? {}) ) {
    if ( en.length < 4 || PCS.has(en) ) continue;
    wordMap.set(en, th);
    // "goblin warrior" in running text: multi-word names also match in lower case.
    if ( en.includes(" ") && !wordMap.has(en.toLowerCase()) ) wordMap.set(en.toLowerCase(), th);
  }
  for ( const [en, th] of Object.entries(DATA.terms ?? {}) ) {
    if ( en.startsWith("_") ) continue;
    wordMap.set(en, th); wordMap.set(en.toLowerCase(), th);
  }
  // English-names mode: names, skills, abilities, conditions and rule words stay English in the
  // text (players say "roll Arcana"); hovering shows the Thai.
  KEEP_EN = new Set();
  if ( !showThaiNames ) {
    const CONDS = ["Blinded", "Charmed", "Deafened", "Exhaustion", "Frightened", "Grappled", "Incapacitated", "Invisible",
      "Paralyzed", "Petrified", "Poisoned", "Prone", "Restrained", "Stunned", "Unconscious",
      "AC", "DC", "HP", "CR", "XP", "STR", "DEX", "CON", "INT", "WIS", "CHA"];
    for ( const k of [...Object.keys(DATA.names ?? {}), ...Object.keys(DATA.meanings ?? {}), ...CONDS] ) KEEP_EN.add(k.toLowerCase());
  }
  const keys = [...new Set([...wordMap.keys()].map(k => k.toLowerCase()))].sort((a, b) => b.length - a.length);
  const esc = k => k.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  wordRE = new RegExp(`(?<![A-Za-z])(${keys.map(esc).join("|")})(?![A-Za-z])`, "gi");
}
let KEEP_EN = new Set();
function hoverFor(en, th) {
  const key = Object.keys(DATA.meanings ?? {}).find(k => k.toLowerCase() === en.toLowerCase());
  return key ? `<strong>${escapeHTML(th)}</strong><p>${escapeHTML(DATA.meanings[key])}</p>` : null;
}
function lookupWord(m) {
  // Names match with their own capitals; game terms match any case.
  return wordMap.get(m) ?? (DATA.terms?.[m] || null) ?? wordMap.get(m.toLowerCase())
    ?? wordMap.get(m[0].toUpperCase() + m.slice(1).toLowerCase()) ?? null;
}
const SKIP = "script, style, code, [contenteditable], prose-mirror, textarea, .thai-dnd5e-term, .thai-dnd5e-name";
// Whole-interface pass (Thai names mode): also leave tooltips (they show the English on purpose),
// text being edited, and chat input alone.
// Chat text people typed themselves stays as written; system cards and rolls are translated.
const SKIP_UI = SKIP + ", #tooltip, pre, #chat-message, .chat-form, [data-no-thai], "
  + ".chat-message .message-content:not(:has(.chat-card, .dice-roll, .card-header, .dnd5e2))";
function thaiizeText(root, skip = SKIP) {
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  const nodes = [];
  for ( let n = walker.nextNode(); n; n = walker.nextNode() ) {
    if ( /[A-Za-z]{2}/.test(n.nodeValue) && !n.parentElement?.closest(skip) ) nodes.push(n);
  }
  for ( const node of nodes ) {
    const text = node.nodeValue;
    wordRE.lastIndex = 0;
    if ( !wordRE.test(text) ) continue;
    wordRE.lastIndex = 0;
    const parent = node.parentElement;
    const plain = !!parent.closest("a, #tooltip, [data-tooltip], [data-tooltip-html], option, button, label");
    // The whole text is one name or term: swap it in place, English on the parent's hover.
    const whole = text.trim();
    const single = whole.length && lookupWord(whole);
    if ( single && wordRE.exec(whole)?.[0].length === whole.length ) {
      wordRE.lastIndex = 0;
      if ( KEEP_EN.has(whole.toLowerCase()) ) {
        if ( !plain && !parent.childElementCount ) {
          const html = hoverFor(whole, single);
          if ( html ) parent.dataset.tooltipHtml = html; else parent.dataset.tooltip = single;
          parent.dataset.thaiEn = "";
        }
        continue;
      }
      node.nodeValue = text.replace(whole, single);
      if ( !plain && !parent.childElementCount ) { parent.dataset.tooltip = whole; parent.dataset.thaiEn = ""; }
      continue;
    }
    wordRE.lastIndex = 0;
    const frag = document.createDocumentFragment();
    let last = 0, changed = false;
    for ( const m of text.matchAll(wordRE) ) {
      const th = lookupWord(m[0]);
      if ( !th ) continue;
      changed = true;
      // "ไทย (english gloss)": the gloss is now Thai too, so drop it instead of saying it twice.
      if ( text[m.index - 1] === "(" && text[m.index + m[0].length] === ")" && /[\u0E00-\u0E7F]\s*\($/.test(text.slice(0, m.index)) ) {
        frag.append(text.slice(last, m.index - 1).replace(/\s+$/, ""));
        last = m.index + m[0].length + 1;
        continue;
      }
      frag.append(text.slice(last, m.index));
      if ( KEEP_EN.has(m[0].toLowerCase()) ) {
        if ( plain ) frag.append(m[0]);
        else {
          const span = document.createElement("span");
          span.className = "thai-dnd5e-term"; span.textContent = m[0];
          const html = hoverFor(m[0], th);
          if ( html ) span.dataset.tooltipHtml = html; else span.dataset.tooltip = th;
          frag.append(span);
          // Damage types: "slashing (ฟัน)" unless a Thai gloss already follows.
          const dt = DAMAGE_TH[m[0].toLowerCase()];
          if ( dt && !/^\s*\(/.test(text.slice(m.index + m[0].length)) ) {
            const g = document.createElement("span"); g.className = "thai-dnd5e-paren"; g.textContent = ` (${dt})`;
            frag.append(g);
          }
        }
      } else if ( plain ) frag.append(th);
      else {
        const span = document.createElement("span");
        span.className = "thai-dnd5e-term"; span.dataset.tooltip = m[0]; span.textContent = th;
        frag.append(span);
      }
      last = m.index + m[0].length;
    }
    if ( !changed ) continue;
    frag.append(text.slice(last));
    node.replaceWith(frag);
  }
}
const TITLE_SEL = "td.attribution-label, .name-stacked .subtitle, .name-stacked .title, .item-name .title, .document-name, .card-header .title, h4.item-name, .item-name > .name";
let showThaiNames = false;
let showParen = false;
const thaiName0 = en => PCS.has(en) ? undefined : (DATA.names?.[en] ?? (showThaiNames ? DATA.terms?.[en] : undefined));
// "Fire Bolt (Legacy)" -> name of "Fire Bolt".
const thaiName = en => thaiName0(en) ?? (/ \(Legacy\)$/.test(en ?? "") ? thaiName0(en.replace(/ \(Legacy\)$/, "")) : undefined);
function addThaiNames(root) {
  for ( const el of root.querySelectorAll(TITLE_SEL) ) {
    if ( el.dataset.thaiName ) continue;
    if ( !showThaiNames && el.matches(".document-name") && el.closest(".actor") ) continue;  // keep actor names
    const en = el.textContent.trim();
    // In the AC breakdown "Shield" is the armor, not the spell.
    const th = (en === "Shield" && el.matches("td.attribution-label")) ? "โล่" : thaiName(en);
    if ( !th ) continue;
    el.dataset.thaiName = th;
    const inTooltip = !!el.closest("#tooltip");
    if ( showThaiNames && !el.childElementCount ) {
      // Thai on screen, English in a small line (inside tooltips) or on hover.
      el.textContent = th;
      el.dataset.english = en;
      if ( inTooltip ) {
        const line = document.createElement("span");
        line.className = "thai-dnd5e-name"; line.textContent = en;
        if ( el.matches("td") ) { line.className = "thai-dnd5e-paren"; line.textContent = ` (${en})`; el.append(line); }
        else el.after(line);
      } else if ( !el.parentElement?.closest("[data-tooltip], [data-tooltip-html]") ) { el.dataset.tooltip = en; el.dataset.thaiEn = ""; }
    } else if ( el.matches("td.attribution-label") ) {
      // AC / HP breakdown tooltip: "Chain Mail (ชุดเกราะโซ่)".
      const paren = document.createElement("span");
      paren.className = "thai-dnd5e-paren"; paren.textContent = ` (${th})`;
      el.append(paren);
    } else if ( inTooltip ) {
      const line = document.createElement("span");
      line.className = "thai-dnd5e-name"; line.textContent = th;
      el.after(line);
    } else {
      if ( !el.closest("[data-tooltip], [data-tooltip-html]") || el.dataset.tooltip !== undefined ) el.dataset.tooltip = th;
      // Lists and chat cards: "Spear (หอก)".
      if ( showParen && !el.matches(".subtitle, .document-name") && !el.querySelector(TITLE_SEL) && !el.querySelector(":scope > .thai-dnd5e-paren") ) {
        const paren = document.createElement("span");
        paren.className = "thai-dnd5e-paren"; paren.textContent = ` (${th})`;
        el.append(paren);
      }
      // Item/spell sheet header: Thai name in a small line under the English name.
      if ( el.matches(".identity-info .document-name, .sheet-header .document-name") && !el.parentElement.querySelector(":scope > .thai-dnd5e-subname") ) {
        const sub = document.createElement("div");
        sub.className = "thai-dnd5e-subname"; sub.textContent = th;
        el.after(sub);
      }
    }
  }
  if ( showThaiNames ) addEnglishHover(root);
}

// Abilities and skills are shown in Thai (via translations); hovering a bare label shows the English.
const ABILITY_TH = { str: ["พละกำลัง", "กำลัง"], dex: ["ความคล่องแคล่ว", "คล่อง"], con: ["ความอึด", "อึด"],
  int: ["สติปัญญา", "สติ"], wis: ["ปัญญาญาณ", "ญาณ"], cha: ["เสน่ห์", "เสน่ห์"] };
let englishOf = null;
function addEnglishHover(root) {
  if ( !englishOf?.size ) return;
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  const hits = [];
  for ( let n = walker.nextNode(); n; n = walker.nextNode() ) {
    const en = englishOf.get(n.nodeValue.trim());
    if ( en ) hits.push([n.parentElement, en]);
  }
  for ( const [el, en] of hits ) {
    if ( !el || el.dataset.tooltip !== undefined || el.closest("#tooltip, [data-tooltip-html], [data-reference-tooltip]") ) continue;
    if ( el.childElementCount ) continue;
    el.dataset.tooltip = en; el.dataset.thaiEn = "";
  }
}
function thaiAbilitySkillNames() {
  const set = (key, value) => {
    if ( !key || !value ) return;
    foundry.utils.setProperty(game.i18n.translations, key, value);
    game.i18n.translations[key] = value;
  };
  englishOf = new Map();
  for ( const [k, a] of Object.entries(CONFIG.DND5E.abilities) ) {
    const th = ABILITY_TH[k]; if ( !th || englishAbilities ) continue;
    englishOf.set(th[0], ENGLISH_LABELS[k] ?? k); englishOf.set(th[1], (ENGLISH_LABELS[k] ?? k));
    set(LABEL_KEYS.abilities[k]?.label, th[0]); set(LABEL_KEYS.abilities[k]?.abbreviation, th[1]);
  }
  for ( const [k, sk] of Object.entries(CONFIG.DND5E.skills) ) {
    const enName = ENGLISH_LABELS[k]; const th = enName && DATA.terms?.[enName];
    if ( !th ) continue;
    englishOf.set(th, enName);
    set(LABEL_KEYS.skills[k], th);
  }
}
// Ability scores in English everywhere (Strength, DEX...): players who know the game read the
// English words; the Thai is on hover. Skills stay English too unless Thai names are on.
let englishAbilities = false;
const ABILITY_EN = { "พละกำลัง": "Strength", "ความคล่องแคล่ว": "Dexterity", "ความอึด": "Constitution",
  "สติปัญญา": "Intelligence", "ปัญญาญาณ": "Wisdom", "เสน่ห์": "Charisma" };
const ABILITY_WORD = new RegExp(`(?<=(?:ทอยเซฟ|เซฟ|เช็ก|ค่า|ความสามารถ|โบนัส|และ|หรือ|แทน|เพิ่ม|ลด|>|\\(|,|^)\\s?)(${Object.keys(ABILITY_EN).join("|")})`, "g");
const TH_CHAR = /[\u0E00-\u0E7F]/;
function englishAbilityText(v) {
  if ( typeof v !== "string" || !v.includes("<") && !TH_CHAR.test(v) ) return v;
  return v.replace(ABILITY_WORD, (m, w, off, str) => {
    const en = ABILITY_EN[w];
    const before = TH_CHAR.test(str[off - 1] ?? "") ? " " : "";
    const after = TH_CHAR.test(str[off + m.length] ?? "") ? " " : "";
    return before + en + after;
  });
}
function englishAbilityData() {
  const walk = o => {
    if ( !o || typeof o !== "object" ) return;
    for ( const k of Object.keys(o) ) {
      const v = o[k];
      if ( typeof v === "string" ) o[k] = englishAbilityText(v); else walk(v);
    }
  };
  for ( const key of ["spells", "texts", "conditions", "fields", "activities"] ) walk(DATA[key]);
  // Don't turn English ability words in descriptions into Thai.
  const ABBR = /^(str|dex|con|int|wis|cha|strength|dexterity|constitution|intelligence|wisdom|charisma)\b/i;
  for ( const k of Object.keys(DATA.terms ?? {}) ) {
    if ( ABBR.test(k) || Object.hasOwn(ABILITY_EN, DATA.terms[k]) ) delete DATA.terms[k];
  }
}
function englishLabels() {
  const fb = key => foundry.utils.getProperty(game.i18n._fallback, key) ?? game.i18n._fallback?.[key];
  const set = (key, v) => { if ( !key || !v ) return; foundry.utils.setProperty(game.i18n.translations, key, v); game.i18n.translations[key] = v; };
  if ( englishAbilities ) for ( const keys of Object.values(LABEL_KEYS.abilities) ) { set(keys.label, fb(keys.label)); set(keys.abbreviation, fb(keys.abbreviation)); }
  if ( !showThaiNames ) for ( const key of Object.values(LABEL_KEYS.skills) ) set(key, fb(key));
}
const LABEL_KEYS = { abilities: {}, skills: {} };
const ENGLISH_LABELS = {};
function captureLabelKeys() {
  for ( const [k, a] of Object.entries(CONFIG.DND5E.abilities) ) {
    LABEL_KEYS.abilities[k] = { label: a.label, abbreviation: a.abbreviation };
  }
  for ( const [k, sk] of Object.entries(CONFIG.DND5E.skills) ) LABEL_KEYS.skills[k] = sk.label;
}
function relabelConfig() {
  for ( const [k, a] of Object.entries(CONFIG.DND5E.abilities) ) {
    const keys = LABEL_KEYS.abilities[k]; if ( !keys ) continue;
    a.label = game.i18n.localize(keys.label); a.abbreviation = game.i18n.localize(keys.abbreviation);
  }
  for ( const [k, sk] of Object.entries(CONFIG.DND5E.skills) ) {
    const key = LABEL_KEYS.skills[k]; if ( key ) sk.label = game.i18n.localize(key);
  }
}
// English labels with no hover of their own (Strength, STR, Advantage...): hover shows the Thai meaning.
const ABBR_FULL = { STR: "Strength", DEX: "Dexterity", CON: "Constitution", INT: "Intelligence", WIS: "Wisdom", CHA: "Charisma" };
function addMeaningTips(root) {
  const els = root.querySelectorAll?.("a, span, label, h3, h4, div, li, strong, th, td") ?? [];
  for ( const el of els ) {
    if ( el.childElementCount || el.dataset.tooltip !== undefined || el.dataset.tooltipHtml !== undefined ) continue;
    const text = el.textContent.trim();
    if ( !text || text.length > 24 ) continue;
    const key = ABBR_FULL[text.toUpperCase()] ?? text;
    const m = DATA.meanings?.[key];
    if ( !m || el.closest("[data-tooltip-html], [data-reference-tooltip], #tooltip, .thai-dnd5e-term") ) continue;
    el.dataset.tooltipHtml = `<div class="thai-dnd5e-meaning-tip"><strong>${escapeHTML(key)}</strong>`
      + `<p><strong>แปลว่า</strong> ${escapeHTML(m)}</p></div>`;
  }
}
function processNode(el) {
  if ( !(el instanceof HTMLElement) ) return;
  addThaiNames(el);
  addMeaningTips(el);
  const blocks = el.matches(".thai-dnd5e") ? [el] : el.querySelectorAll(".thai-dnd5e");
  for ( const b of blocks ) thaiizeText(b);
  if ( showThaiNames && !el.closest("#tooltip") ) { thaiizeText(el, SKIP_UI); thaiizeAttributes(el); }
  else if ( !showThaiNames ) addNameLabelTips(el);
}
// Names that only live in attributes: hover text (aria-label behind an empty data-tooltip),
// titles and placeholders. Our own English hovers carry data-thai-en and are left alone.
function thaiizeAttributes(root) {
  const els = root.matches?.("[aria-label], [title], [placeholder], [data-tooltip]") ? [root] : [];
  els.push(...root.querySelectorAll("[aria-label], [title], [placeholder], [data-tooltip]"));
  for ( const el of els ) {
    if ( el.dataset.thaiEn !== undefined || el.closest(SKIP_UI) ) continue;
    for ( const attr of ["aria-label", "title", "placeholder", "data-tooltip"] ) {
      const v = el.getAttribute(attr)?.trim();
      if ( !v || !/[A-Za-z]{2}/.test(v) || /[\u0E00-\u0E7F]/.test(v) ) continue;
      const th = lookupWord(v);
      if ( !th ) continue;
      el.setAttribute(attr, th);
      if ( attr === "aria-label" && el.dataset.tooltip === "" ) {
        el.dataset.tooltipHtml = `<strong>${escapeHTML(th)}</strong><span class="thai-dnd5e-name">${escapeHTML(v)}</span>`;
      }
    }
  }
}
// Icon-only tiles (container tiles on the inventory tab): the hover label is the aria-label name.
function addNameLabelTips(root) {
  const els = root.matches?.("[aria-label][data-tooltip='']") ? [root] : [];
  els.push(...root.querySelectorAll("[aria-label][data-tooltip='']"));
  for ( const el of els ) {
    if ( el.dataset.tooltipHtml || el.closest("#tooltip") ) continue;
    const en = el.getAttribute("aria-label").trim();
    const th = thaiName(en);
    if ( !th ) continue;
    el.dataset.tooltipHtml = showParen
      ? `${escapeHTML(en)} <span class="thai-dnd5e-paren">(${escapeHTML(th)})</span>`
      : `<strong>${escapeHTML(en)}</strong><span class="thai-dnd5e-name">${escapeHTML(th)}</span>`;
  }
}
function startDisplayLayer() {
  buildWords();
  processNode(document.body);
  const pending = new Set();
  let scheduled = false;
  new MutationObserver(records => {
    for ( const r of records ) for ( const n of r.addedNodes ) if ( n.nodeType === 1 ) pending.add(n);
    if ( scheduled || !pending.size ) return;
    scheduled = true;
    requestAnimationFrame(() => {
      scheduled = false;
      const nodes = [...pending]; pending.clear();
      for ( const n of nodes ) if ( n.isConnected ) {
        try { processNode(n); } catch(err) { console.error(`${MODULE_ID} |`, err); }
      }
    });
  }).observe(document.body, { childList: true, subtree: true });
}

// Roll cards say e.g. "เช็ก Wisdom (Perception)": hovering the line shows what the words mean.
function addRollTooltip(message, html) {
  const sys = message.system ?? {};
  const names = [];
  // Meanings are keyed by the English name; labels may already be Thai.
  if ( sys.skill ) names.push(ENGLISH_LABELS[sys.skill] ?? CONFIG.DND5E.skills[sys.skill]?.label);
  if ( sys.ability ) names.push(ENGLISH_LABELS[sys.ability] ?? CONFIG.DND5E.abilities[sys.ability]?.label);
  const lines = names.filter(n => n && DATA.meanings[n])
    .map(n => `<p><strong>${escapeHTML(n)}</strong> ${escapeHTML(DATA.meanings[n])}</p>`);
  if ( !lines.length ) return;
  const el = html.querySelector(".flavor-text");
  if ( !el ) return;
  el.dataset.tooltipHtml = `<div class="thai-dnd5e" lang="th">${lines.join("")}</div>`;
  el.dataset.tooltipDirection = "LEFT";
  el.classList.add("thai-dnd5e-hint");
}

// Run after base data and again after derived data: dnd5e fills some descriptions
// (e.g. items on premade heroes) only while deriving. A text already in Thai has no
// entry, so the second pass leaves it alone.
// GM-facing text: effect descriptions, monster biographies, roll tables and their results.
function swapHTML(obj, key) {
  const v = obj?.[key];
  if ( typeof v !== "string" || !v || v.startsWith('<div class="thai-dnd5e"') ) return;
  let e = textEntry(v), tail = "";
  if ( !e ) {
    // dnd5e appends a token-art credit to many premade biographies at runtime.
    const i = v.search(/<p>(?:<em>)?\s*Token artwork by/);
    if ( i >= 0 ) {
      const head = v.slice(0, i).trim();
      e = head.replace(/<[^>]+>/g, "").trim() ? textEntry(head) : { desc: head };
      tail = v.slice(i).replaceAll("Token artwork by", "ภาพโทเคนโดย");
    }
  }
  if ( e && (e.desc || tail) ) obj[key] = `<div class="thai-dnd5e" lang="th">${e.desc}${tail}</div>`;
}
const translateEffect = effect => swapHTML(effect, "description");
const translateActor = actor => swapHTML(actor.system?.details?.biography, "value");
const translateTable = table => swapHTML(table, "description");
const translateResult = result => swapHTML(result, "description");

function wrapPrepare(cls, fn) {
  const proto = cls.prototype;
  for ( const method of ["prepareBaseData", "prepareDerivedData"] ) {
    const original = proto[method];
    proto[method] = function(...args) {
      const result = original.apply(this, args);
      try { fn(this); } catch(err) { console.error(`${MODULE_ID} |`, err); }
      return result;
    };
  }
}

// Foundry's first-launch tips are saved into chat in whatever language the GM had
// when the world was created; show them in the current language instead.
function translateWelcome(message, html) {
  if ( !message.getFlag?.("core", "nue") || game.i18n.lang === "en" ) return;
  const box = html.querySelector(".message-content");
  if ( !box ) return;
  const L = k => game.i18n.localize(`NUE.${k}`);
  const invite = message.content.includes('nue">' + (game.i18n._fallback?.NUE?.FirstLaunchInvite ?? "Inviting Your Players"))
    || message.content.includes("FirstLaunchInvite") || /Inviting Your Players|Invitation Links/.test(message.content);
  const parts = invite ? ["FirstLaunchInvite", "FirstLaunchInviteBody", "FirstLaunchTroubleshooting"]
    : ["FirstLaunchHeader", "FirstLaunchBody", "FirstLaunchKB"];
  box.innerHTML = `<h3 class="nue">${L(parts[0])}</h3><p class="nue">${L(parts[1])}</p>`
    + `<p class="nue">${L(parts[2])}</p><footer class="nue">${L("FirstLaunchHint")}</footer>`;
}

function thaiCanvasNames() {
  const T = foundry.canvas?.placeables?.Token ?? CONFIG.Token.objectClass;
  const orig = T?.prototype?._refreshNameplate;
  if ( !orig ) return;
  T.prototype._refreshNameplate = function(...args) {
    const r = orig.apply(this, args);
    const th = thaiName(this.document.name);
    if ( th && this.nameplate ) this.nameplate.text = th;
    return r;
  };
}
function spacedLists() {
  const orig = game.i18n.getListFormatter.bind(game.i18n);
  game.i18n.getListFormatter = function(options) {
    const f = orig(options);
    return new Proxy(f, { get(t, prop) {
      if ( prop === "format" ) return list => t.format(list).replace(/(?<=\S)(และ|หรือ)/g, " $1").replace(/(และ|หรือ)(?=\S)/g, "$1 ");
      const v = t[prop]; return typeof v === "function" ? v.bind(t) : v;
    } });
  };
}

Hooks.once("init", () => {
  game.settings.register(MODULE_ID, "enabled", {
    name: "แสดงคำอธิบายภาษาไทย",
    hint: "แสดงคำอธิบายคาถา สกิลของคลาส เผ่า ไอเทม มอนสเตอร์ สภาวะ กฎ และตารางสุ่ม (SRD) เป็นภาษาไทย ปิดแล้วกลับเป็นต้นฉบับ (ต้องโหลดหน้าใหม่)",
    scope: "client", config: true, type: Boolean, default: true, requiresReload: true
  });
  game.settings.register(MODULE_ID, "gmBox", {
    name: "กล่องสรุป \"ใครทอยอะไร\"",
    hint: "แสดงกล่องสรุปสั้น ๆ ไว้บนสุดของคำอธิบายคาถา ให้ GM และผู้เล่นรู้ทันทีว่าต้องทอยอะไร (ต้องโหลดหน้าใหม่)",
    scope: "client", config: true, type: Boolean, default: true, requiresReload: true
  });
  game.settings.register(MODULE_ID, "thaiWords", {
    name: "แปลคำอังกฤษในคำอธิบาย + ชี้ชื่อเห็นภาษาไทย",
    hint: "เปลี่ยนคำอังกฤษที่ปนในคำอธิบาย (เช่น Dexterity, fire, Prone) เป็นไทย ชี้แล้วเห็นคำอังกฤษเดิม และชี้ชื่อคาถา/ไอเทม/สกิลแล้วเห็นชื่อไทย (ต้องโหลดหน้าใหม่)",
    scope: "client", config: true, type: Boolean, default: true, requiresReload: true
  });
  game.settings.register(MODULE_ID, "thaiNames", {
    name: "ไทยทั้งหมด: ชื่อเป็นภาษาไทย (ชี้เมาส์เห็นชื่ออังกฤษ)",
    hint: "แสดงชื่อค่าสถานะ ทักษะ คาถา ไอเทม ความสามารถ เอฟเฟกต์ มอนสเตอร์ บทกฎ ตาราง และโฟลเดอร์เป็นภาษาไทย ชื่อตัวละครผู้เล่นคงเดิม ชี้เมาส์ที่ชื่อแล้วเห็นชื่ออังกฤษ ต้องตั้งภาษาเป็นไทย (ต้องโหลดหน้าใหม่)",
    scope: "client", config: true, type: Boolean, default: false, requiresReload: true
  });
  game.settings.register(MODULE_ID, "englishAbilities", {
    name: "ค่าความสามารถเป็นภาษาอังกฤษ (Strength, DEX …)",
    hint: "แสดงค่าความสามารถทั้ง 6 เป็นภาษาอังกฤษทั้งบนชีต การ์ดทอย และในคำอธิบาย เช่น \"ทอยเซฟ Dexterity\" แทน \"ทอยเซฟความคล่องแคล่ว\" ชี้ที่ชื่อบนชีตแล้วเห็นความหมายไทย (ต้องโหลดหน้าใหม่)",
    scope: "client", config: true, type: Boolean, default: true, requiresReload: true
  });
  game.settings.register(MODULE_ID, "thaiParen", {
    name: "ชื่อไทยในวงเล็บหลังชื่ออังกฤษ",
    hint: "ในรายการอาวุธ อุปกรณ์ คาถา และความสามารถบนชีต และบนการ์ดแชท แสดงเป็น \"Spear (หอก)\" (ใช้เมื่อไม่ได้เปิดชื่อเป็นภาษาไทย) (ต้องโหลดหน้าใหม่)",
    scope: "client", config: true, type: Boolean, default: true, requiresReload: true
  });
  if ( !game.settings.get(MODULE_ID, "enabled") ) return;
  englishAbilities = game.settings.get(MODULE_ID, "englishAbilities");
  if ( englishAbilities ) englishAbilityData();
  showThaiNames = game.settings.get(MODULE_ID, "thaiNames") && game.settings.get("core", "language") === "th";
  showParen = !showThaiNames && game.settings.get(MODULE_ID, "thaiParen");
  captureLabelKeys();
  Hooks.once("i18nInit", englishLabels);
  if ( game.settings.get("core", "language") === "th" ) Hooks.once("i18nInit", spacedLists);
  Hooks.once("setup", relabelConfig);
  if ( showThaiNames ) {
    Hooks.once("i18nInit", () => {
      // English names come from the fallback (English) dictionary.
      for ( const [k, keys] of Object.entries(LABEL_KEYS.abilities) ) ENGLISH_LABELS[k] = foundry.utils.getProperty(game.i18n._fallback, keys.label) ?? game.i18n._fallback?.[keys.label];
      for ( const [k, key] of Object.entries(LABEL_KEYS.skills) ) ENGLISH_LABELS[k] = foundry.utils.getProperty(game.i18n._fallback, key) ?? game.i18n._fallback?.[key];
      thaiAbilitySkillNames();
    });
    thaiCanvasNames();
  }
  showGmBox = game.settings.get(MODULE_ID, "gmBox");
  wrapPrepare(CONFIG.Item.documentClass, translateItem);
  wrapPrepare(CONFIG.JournalEntryPage.documentClass, translatePage);
  wrapPrepare(CONFIG.ActiveEffect.documentClass, translateEffect);
  wrapPrepare(CONFIG.Actor.documentClass, translateActor);
  wrapPrepare(CONFIG.RollTable.documentClass, translateTable);
  wrapPrepare(CONFIG.TableResult.documentClass, translateResult);
  Hooks.on("renderChatMessageHTML", addRollTooltip);
  Hooks.on("renderChatMessageHTML", translateWelcome);
  if ( game.settings.get(MODULE_ID, "thaiWords") || showThaiNames ) Hooks.once("ready", startDisplayLayer);
  console.log(`${MODULE_ID} | Thai text ready: ${Object.keys(DATA.spells).length} spells, `
    + `${Object.keys(DATA.texts).length} other texts, `
    + `${Object.keys(DATA.conditions).length} condition pages`);
});
