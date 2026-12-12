"""Build the fictional examples site.

1. Copies the shared files from the tools-map checkout (a sibling folder, mrfps-tools-site):
   styles.css, data.js, entities.js and logic.js -> shared/
2. Validates data/world.json and data/b*.json with data/check.py (fields, enum values, ids,
   relation direction and properties against the ontology schema, and coverage of every input
   and output of each logic record). Refuses to build if there are errors.
3. Writes examples.js (window.MRFPS_EXAMPLES).

Expected layout (all three repositories side by side):
  mrfps-examples-site/   this repository
  mrfps-tools-site/      https://github.com/giladkeinan/MRFPS-Tools-Map
  mrfps-ontology-app/    https://github.com/giladkeinan/MRFPS-Ontology-App

Run:  python -X utf8 scripts/build.py
"""
import glob
import json
import pathlib
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
TOOLS = ROOT.parent / "mrfps-tools-site"
SHARED = ["styles.css", "data.js", "entities.js", "logic.js"]


def main():
    for name in SHARED:
        shutil.copyfile(TOOLS / name, ROOT / "shared" / name)
    print(f"copied {', '.join(SHARED)} from {TOOLS.name}")
    r = subprocess.run([sys.executable, "-X", "utf8", str(DATA / "check.py")], capture_output=True, text=True, encoding="utf-8")
    print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr)
    if r.returncode:
        print(r.stdout)
        raise SystemExit("examples have errors; not building")
    world = json.loads((DATA / "world.json").read_text(encoding="utf-8"))
    examples = {}
    for f in sorted(glob.glob(str(DATA / "b*.json"))):
        examples.update(json.loads(pathlib.Path(f).read_text(encoding="utf-8")))
    out = {"world": world, "examples": examples}
    (ROOT / "examples.js").write_text(
        "/* נוצר אוטומטית מ-scripts/build.py – לא לערוך ידנית. כל הנתונים בדויים. */\n"
        "window.MRFPS_EXAMPLES = " + json.dumps(out, ensure_ascii=False) + ";\n", encoding="utf-8")
    print(f"wrote examples.js: {len(examples)} examples, {len(world['nodes'])} world nodes")


if __name__ == "__main__":
    main()
