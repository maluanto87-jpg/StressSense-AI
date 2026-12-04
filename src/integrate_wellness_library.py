
from pathlib import Path
import shutil
import sys

src_dir = Path(r"D:\StressSenseAI\frontend\src")
app_file = src_dir / "App.jsx"
library_file = src_dir / "WellnessLibrary.jsx"
backup_dir = Path(r"D:\StressSenseAI_Backups")

if not app_file.exists():
    sys.exit("ERROR: App.jsx not found. No changes made.")

if not library_file.exists():
    sys.exit("ERROR: WellnessLibrary.jsx not found. No changes made.")

source = app_file.read_text(encoding="utf-8")

import_anchor = 'import "./App.css";'
section_anchor = '      <section className="panel exercise-section">'
import_line = 'import WellnessLibrary from "./WellnessLibrary";'
component_line = "      <WellnessLibrary latest={latest} />"

if import_line in source or component_line in source:
    sys.exit("STOP: Library integration already exists. No changes made.")

if source.count(import_anchor) != 1:
    sys.exit("ERROR: Import anchor is not unique. No changes made.")

if source.count(section_anchor) != 1:
    sys.exit("ERROR: Exercise section anchor is not unique. No changes made.")

updated = source.replace(
    import_anchor,
    import_anchor + "\n" + import_line,
    1
)

updated = updated.replace(
    section_anchor,
    component_line + "\n\n" + section_anchor,
    1
)

backup_dir.mkdir(parents=True, exist_ok=True)
backup_file = backup_dir / "App.jsx_before_library_integration.jsx"

if backup_file.exists():
    sys.exit(
        f"STOP: Backup already exists at {backup_file}. "
        "No changes made."
    )

shutil.copy2(app_file, backup_file)
app_file.write_text(updated, encoding="utf-8")

print("SUCCESS: Wellness Library connected to App.jsx.")
print(f"Backup: {backup_file}")
print("Added import and component without replacing existing sections.")
