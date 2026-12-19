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

function spellHTML(entry) {
  let box = "";
  if ( showGmBox && entry.gm?.length ) {
    const lines = entry.gm.map(l => `<li>${escapeHTML(l)}</li>`).join("");
    box = `<div class="thai-dnd5e-gm"><p class="thai-dnd5e-gm-title">${escapeHTML(entry.th)}`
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

function translateItem(item) {
  if ( item.getFlag?.(MODULE_ID, "keepEnglish") ) return;
  translateActivities(item);
  const description = item.system?.description;
  if ( !description?.value ) return;
  let entry = null;
  if ( item.type === "spell" ) {
    const id = spellSourceId(item);
    entry = id && DATA.spells[id];
  }
  entry ||= textEntry(description.value);
  if ( entry ) description.value = spellHTML(entry);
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

// Roll cards say e.g. "เช็ก Wisdom (Perception)": hovering the line shows what the words mean.
function addRollTooltip(message, html) {
  const sys = message.system ?? {};
  const names = [];
  if ( sys.skill ) names.push(CONFIG.DND5E.skills[sys.skill]?.label);
  if ( sys.ability ) names.push(CONFIG.DND5E.abilities[sys.ability]?.label);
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

Hooks.once("init", () => {
  game.settings.register(MODULE_ID, "enabled", {
    name: "แสดงคำอธิบายภาษาไทย",
    hint: "แสดงคำอธิบายคาถา สกิลของคลาส เผ่า ไอเทม มอนสเตอร์ และสภาวะ (SRD) เป็นภาษาไทย ชื่อยังเป็นภาษาอังกฤษ ปิดแล้วกลับเป็นต้นฉบับ (ต้องโหลดหน้าใหม่)",
    scope: "client", config: true, type: Boolean, default: true, requiresReload: true
  });
  game.settings.register(MODULE_ID, "gmBox", {
    name: "กล่องสรุป \"ใครทอยอะไร\"",
    hint: "แสดงกล่องสรุปสั้น ๆ ไว้บนสุดของคำอธิบายคาถา ให้ GM และผู้เล่นรู้ทันทีว่าต้องทอยอะไร (ต้องโหลดหน้าใหม่)",
    scope: "client", config: true, type: Boolean, default: true, requiresReload: true
  });
  if ( !game.settings.get(MODULE_ID, "enabled") ) return;
  showGmBox = game.settings.get(MODULE_ID, "gmBox");
  wrapPrepare(CONFIG.Item.documentClass, translateItem);
  wrapPrepare(CONFIG.JournalEntryPage.documentClass, translatePage);
  Hooks.on("renderChatMessageHTML", addRollTooltip);
  console.log(`${MODULE_ID} | Thai text ready: ${Object.keys(DATA.spells).length} spells, `
    + `${Object.keys(DATA.texts).length} other texts, `
    + `${Object.keys(DATA.conditions).length} condition pages`);
});
