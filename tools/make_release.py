"""Build the files for a GitHub release.

    python tools/make_release.py --repo OWNER/REPO

Writes dist/module.json and dist/module.zip. Upload BOTH as assets of a GitHub release
tagged v<version> (version is read from module.json). Friends install with the manifest URL
    https://github.com/OWNER/REPO/releases/latest/download/module.json
and later get updates from Foundry's "Update" button.
"""
import argparse, json, pathlib, zipfile, sys
sys.stdout.reconfigure(encoding="utf-8")
root = pathlib.Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser()
ap.add_argument("--repo", required=True, help="GitHub OWNER/REPO, e.g. somebody/foundry-thai-dnd5e")
args = ap.parse_args()
if args.repo.count("/") != 1: sys.exit("--repo must look like OWNER/REPO")

mod = json.loads((root / "module.json").read_text(encoding="utf-8"))
ver = mod["version"]
base = f"https://github.com/{args.repo}"
mod["url"] = base
mod["manifest"] = f"{base}/releases/latest/download/module.json"
mod["download"] = f"{base}/releases/download/v{ver}/module.zip"
mod["bugs"] = f"{base}/issues"
mod["readme"] = f"{base}#readme"

# Fill the install link into README.md (first real run only; placeholders stay for a test --repo OWNER/...).
readme = root / "README.md"
text = readme.read_text(encoding="utf-8")
if not args.repo.startswith("OWNER/") and "MANIFEST_URL" in text:
    readme.write_text(text.replace("MANIFEST_URL", mod["manifest"]).replace("ISSUES_URL", mod["bugs"]), encoding="utf-8")
    print("README.md: install link filled in")

# Only what Foundry loads at runtime, plus readme and licence.
FILES = ["README.md", "LICENSE.md"]
DIRS = ["scripts", "lang", "styles"]
missing = [p for p in mod["esmodules"] + mod["styles"] + [l["path"] for l in mod["languages"]] if not (root / p).exists()]
if missing: sys.exit(f"missing files named in module.json: {missing}")

dist = root / "dist"; dist.mkdir(exist_ok=True)
manifest = json.dumps(mod, ensure_ascii=False, indent=2)
(dist / "module.json").write_text(manifest, encoding="utf-8")
with zipfile.ZipFile(dist / "module.zip", "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    z.writestr("module.json", manifest)
    for f in FILES: z.write(root / f, f)
    for d in DIRS:
        for p in sorted((root / d).rglob("*")):
            if p.is_file() and "__pycache__" not in p.parts: z.write(p, p.relative_to(root).as_posix())
size = (dist / "module.zip").stat().st_size / 1e6
print(f"v{ver}  dist/module.json  dist/module.zip ({size:.1f} MB)")
print(f"manifest URL for friends: {mod['manifest']}")
print(f"release tag: v{ver}  (upload both files from dist/)")
