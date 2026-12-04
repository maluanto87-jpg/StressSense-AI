
from pathlib import Path
import re
import shutil

app = Path(r"D:\StressSenseAI\frontend\src\App.jsx")
backup = Path(r"D:\StressSenseAI\frontend\src\App.jsx.before_display_update")

if not app.exists():
    raise SystemExit("ERROR: App.jsx not found. No changes made.")

source = app.read_text(encoding="utf-8")

# Only change the displayed score/range in the Overview.
old_score = '<strong>{latest.wellnessScore}%</strong>'
new_score = '<strong>{wellnessScore}%</strong>'

old_level = '{latest.level}'
new_level = '{wellnessLevel}'

if old_score not in source:
    raise SystemExit("ERROR: Expected Overview score line not found. No changes made.")

if old_level not in source:
    raise SystemExit("ERROR: Expected Overview level line not found. No changes made.")

# Replace only the first matching Overview score and level.
updated = source.replace(old_score, new_score, 1)
updated = updated.replace(
    'className={`level-text level-${latest.level.toLowerCase()}`}',
    'className={`level-text level-${wellnessLevel.toLowerCase()}`}',
    1
)

# Make recommendations respond to current form values.
updated = updated.replace(
    'recommendationSets[latest?.level ?? wellnessLevel]',
    'recommendationSets[wellnessLevel]',
    1
)

if updated == source:
    raise SystemExit("ERROR: No changes were applied.")

if not backup.exists():
    shutil.copy2(app, backup)

app.write_text(updated, encoding="utf-8")

print("SUCCESS: Overview score, range and recommendations now use current form values.")
print("Backup:", backup)
print("Design and Stress Trigger Detective code preserved.")
