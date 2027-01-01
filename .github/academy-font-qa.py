"""Small dependency-free acceptance gate for the public Academy typography."""
from pathlib import Path
import hashlib, json, re, struct, subprocess, sys

ROOT = Path(__file__).resolve().parents[1]
FONT = ROOT / "assets/Vazirmatn-Variable.woff2"
MANIFEST = ROOT / "release-manifest.json"
EXPECTED_FONT = "4e3fa217d38fdafc1fea4414ceb58ca5e662cf0ab5fa735a8c8c20e8b42cad92"
CHECKS = 0

def check(condition, message):
    global CHECKS
    if not condition:
        raise AssertionError(message)
    CHECKS += 1
    print("PASS", message)

def sha(data):
    return hashlib.sha256(data).hexdigest()

manifest = json.loads(MANIFEST.read_text())
for name, digest in manifest["files"].items():
    file = ROOT / name
    check(file.is_file() and sha(file.read_bytes()) == digest, f"manifest SHA256: {name}")
check(sha(FONT.read_bytes()) == EXPECTED_FONT, "exact pinned official variable Vazirmatn")
header = FONT.read_bytes()[:48]
magic, flavor, length, num_tables, reserved, total_size, comp_size = struct.unpack(">4sIIHHII", header[:24])
check(magic == b"wOF2" and length == FONT.stat().st_size and num_tables > 0 and reserved == 0 and comp_size > 0, "WOFF2 binary header")
license_text = (ROOT/"assets/Vazirmatn-OFL.txt").read_text()
check("SIL OPEN FONT LICENSE Version 1.1" in license_text and "Vazirmatn Project Authors" in license_text, "font license included")
check("official list of authors" in (ROOT/"assets/Vazirmatn-AUTHORS.txt").read_text(), "font attribution included")
css = (ROOT/"styles/academy.css").read_text()
html = (ROOT/"index.html").read_text()
check("fonts.googleapis.com" not in css and "fonts.gstatic.com" not in css, "no external Google Fonts dependency")
check("font-family:Vazirmatn" in css and "font-weight:100 900" in css and "font-display:swap" in css, "variable font family/range and swap")
check("url('../assets/Vazirmatn-Variable.woff2')" in css, "font URL is valid for project subpath")
check('href="assets/Vazirmatn-Variable.woff2" as="font" type="font/woff2" crossorigin' in html, "same-origin font preload")
check("font:16px/1.8 Vazirmatn,Tahoma,Arial,sans-serif" in css and "font-family:Inter,Arial,sans-serif;direction:ltr" in css, "original Persian and English fallback order")
check('<html lang="fa" dir="rtl"' in html and '<meta name="viewport" content="width=device-width,initial-scale=1">' in html, "RTL and mobile meta preserved")
check('<link rel="canonical" href="https://mohammadrezahalakoo.github.io/trust-intelligence-academy-pages/">' in html, "canonical kept")

# Optional strict scope gate for this one typography-only release, not future content edits.
if len(sys.argv) == 3 and sys.argv[1] == "--baseline":
    base = sys.argv[2]
    def old(path):
        return subprocess.check_output(["git","show",f"{base}:{path}"],cwd=ROOT)
    prior = json.loads(old("release-manifest.json"))
    same = [x for x in prior["files"] if x not in {"index.html","styles/academy.css"}]
    for name in same:
        check((ROOT/name).read_bytes()==old(name), f"unchanged baseline: {name}")
    baseline_css = old("styles/academy.css").decode()
    check(css.split("\n",1)[1] == baseline_css.split("\n",1)[1], "only @import replaced in CSS; all original design declarations identical")
    oldlink='<link rel="stylesheet" href="styles/academy.css?v=4.9">'
    newlink='<link rel="preload" href="assets/Vazirmatn-Variable.woff2" as="font" type="font/woff2" crossorigin>\n<link rel="stylesheet" href="styles/academy.css?v=4.9.1">'
    check(html == old("index.html").decode().replace(oldlink,newlink), "only font preload/cache bust changed in HTML")

check(html.count('data-concept-preview="rag"') == 1 and 'data-pipeline="rag"' not in html, 'SSR dashboard uses one compact concept preview, not a duplicate active pipeline')
check('href="./lessons/m9/"' in html and (ROOT/'lessons/m9/index.html').is_file(), 'dashboard preview has real static lesson fallback')
check(len(list((ROOT/'lessons').glob('*/index.html'))) == 79, 'all 79 public static lessons retained')
print(f"{CHECKS} checks passed")
