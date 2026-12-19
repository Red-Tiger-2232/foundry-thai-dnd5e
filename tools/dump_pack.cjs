// Usage: Foundry.exe (ELECTRON_RUN_AS_NODE=1) dump_pack.cjs <packDir> <out.json>
const path = require("path"), fs = require("fs"), os = require("os");
const appMods = path.join(process.env.LOCALAPPDATA, "Programs/Foundry Virtual Tabletop/resources/app/node_modules");
const { ClassicLevel } = require(path.join(appMods, "classic-level"));
(async () => {
  const [src, out] = process.argv.slice(2);
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "pack-"));
  for (const f of fs.readdirSync(src)) if (f !== "LOCK") fs.copyFileSync(path.join(src, f), path.join(tmp, f));
  const db = new ClassicLevel(tmp, { valueEncoding: "json" });
  const rows = [];
  for await (const [k, v] of db.iterator()) rows.push({ key: k, ...v });
  await db.close();
  fs.writeFileSync(out, JSON.stringify(rows));
  console.log(out, rows.length);
})();
