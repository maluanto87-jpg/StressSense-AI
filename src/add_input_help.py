
from pathlib import Path
import shutil

app = Path(r"D:\StressSenseAI\frontend\src\App.jsx")
backup_dir = Path(r"D:\StressSenseAI_Backups")
source = app.read_text(encoding="utf-8")

replacements = [
    (
        '<span>Heart rate (bpm)</span>',
        '''<span>Heart rate (bpm)</span>
                <small className="muted">
                  Heartbeats per minute. Use your measured reading.
                </small>'''
    ),
    (
        '<span>EDA</span>',
        '''<span>EDA</span>
                <small className="muted">
                  Electrodermal activity. Use the original unit from your
                  sensor or dataset.
                </small>'''
    ),
    (
        '<span>HRV</span>',
        '''<span>HRV</span>
                <small className="muted">
                  Heart rate variability. Check your device or dataset for
                  the measurement unit.
                </small>'''
    ),
    (
        '<span>Sleep (hours)</span>',
        '''<span>Sleep (hours)</span>
                <small className="muted">
                  Total sleep duration in hours.
                </small>'''
    ),
]

# Match temperature label without relying on the special degree character.
temperature_start = source.find("<span>Skin temperature")
if temperature_start < 0:
    raise SystemExit("ERROR: Skin temperature label not found. No changes made.")

temperature_end = source.find("</span>", temperature_start)
if temperature_end < 0:
    raise SystemExit("ERROR: Temperature label is incomplete. No changes made.")

temperature_label = source[temperature_start:temperature_end + len("</span>")]
temperature_help = temperature_label + '''
                <small className="muted">
                  Use the skin-temperature reading in degrees Celsius.
                </small>'''

replacements.append((temperature_label, temperature_help))

for old, new in replacements:
    if source.count(old) != 1:
        raise SystemExit(
            f"ERROR: Expected label not found exactly once: {old!r}. "
            "No changes made."
        )

updated = source
for old, new in replacements:
    updated = updated.replace(old, new, 1)

backup_dir.mkdir(parents=True, exist_ok=True)
backup = backup_dir / "App.jsx_before_input_help"
shutil.copy2(app, backup)
app.write_text(updated, encoding="utf-8")

print("SUCCESS: Input help text added.")
print(f"Backup created: {backup}")
