"""Standalone visual comparison using the real Eventyay Choices assets."""
import pathlib
import subprocess
import sys

out = pathlib.Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
static = pathlib.Path("app/eventyay/static")
base = "121fb3930f4db3e80a6638a4a130693e98b354c7"
labels = ("All speakers", "Confirmed speakers", "Missing biography",
          "Missing speaker photo", "Non-accepted submitters",
          "Fehlende Angaben zur Sprecherbiografie")
options = "".join(f"<option>{label}</option>" for label in labels)

for name, rev in (("before", base), ("after", "HEAD")):
    root = out / name
    root.mkdir()
    for asset in ("vendored/choices/choices.min.css", "vendored/choices/choices.min.js",
                  "common/css/_forms.css", "common/css/_dropdown.css",
                  "common/js/dropdown.js"):
        (root / pathlib.Path(asset).name).write_bytes(subprocess.check_output(
            ["git", "show", f"{rev}:{static / asset}"]
        ))
    (root / "index.html").write_text(f"""<!doctype html>
<html lang="en"><meta charset="utf-8">
<link rel="stylesheet" href="choices.min.css">
<link rel="stylesheet" href="_forms.css">
<link rel="stylesheet" href="_dropdown.css">
<style>
:root {{ --color-text-input: #333; --color-bg: #fff; --color-border: #ccc;
  --size-border-radius: 4px; --color-grey: #666; --color-primary-light: #9dbce9; }}
* {{ box-sizing: border-box; }}
body {{ font: 16px Arial,sans-serif; margin: 24px; background: #fff; color: #20252b; }}
.field {{ width: 125px; }}
label {{ display: block; margin-bottom: 8px; font-weight: 600; }}
</style>
<label for="speaker">Speaker status</label>
<div class="field"><select id="speaker" multiple>{options}</select></div>
<script>
window.requestAnimationFrame = callback => setTimeout(() => callback(performance.now()), 16);
window.cancelAnimationFrame = clearTimeout;
</script>
<script src="choices.min.js"></script>
<script src="dropdown.js" type="module"></script>
<script>
window.addEventListener('load', () => {{
  const choices = new Choices(document.querySelector('#speaker'), {{
    itemSelectText: '', allowHTML: false, shouldSort: false
  }});
  choices.showDropdown(true);
}});
</script></html>""", encoding="utf-8")

(out / "index.html").write_text("""<!doctype html><html lang="en">
<meta charset="utf-8"><title>Eventyay dropdown comparison</title>
<style>
* {box-sizing:border-box}
body {margin:0;padding:24px;background:#f4f6f8;font-family:Arial,sans-serif;color:#20252b}
h1 {margin:0 0 8px;font-size:24px}
p {margin:0 0 22px;color:#495462;font-size:14px}
.grid {display:grid;grid-template-columns:1fr 1fr;gap:18px}
section {overflow:hidden;background:#fff;border:1px solid #d4dbe1;border-radius:8px}
h2 {margin:0;padding:14px 24px;background:#e8edf1;font-size:17px}
iframe {display:block;border:0;width:100%;height:450px}
</style>
<h1>Dropdown word wrapping — issue #8550</h1>
<p>Isolated Choices.js component using the original and patched Eventyay assets · identical 125px fields</p>
<div class="grid">
<section><h2>Before · upstream dev</h2><iframe src="before/index.html"></iframe></section>
<section><h2>After · PR #8553</h2><iframe src="after/index.html"></iframe></section>
</div></html>""", encoding="utf-8")
