
from pathlib import Path
import shutil

app = Path(r"D:\StressSenseAI\frontend\src\App.jsx")
backup = Path(r"D:\StressSenseAI_Backups\App.jsx_before_trend_updates")

if not app.exists():
    raise SystemExit("ERROR: App.jsx not found.")

if not backup.exists():
    raise SystemExit("ERROR: Original backup not found. No changes made.")

source = app.read_text(encoding="utf-8")

# Avoid adding the same charts twice.
if 'title="EDA Trend"' in source:
    raise SystemExit("INFO: EDA Trend already exists. No changes made.")

# Find the existing Sleep Hours chart without matching any emoji.
title_pos = source.find('title="Sleep Hours Trend"')

if title_pos == -1:
    raise SystemExit("ERROR: Sleep Hours chart title not found. No changes made.")

start = source.rfind("<MiniChart", 0, title_pos)
end = source.find("/>", title_pos)

if start == -1 or end == -1:
    raise SystemExit("ERROR: Could not locate the Sleep chart block.")

end += 2
sleep_block = source[start:end]

if "sleepHours" not in sleep_block or "chartEntries" not in sleep_block:
    raise SystemExit("ERROR: Sleep chart validation failed. No changes made.")

# Match the indentation of the existing chart.
line_start = source.rfind("\n", 0, start) + 1
indent = source[line_start:start]

extra_charts = f"""

{indent}<MiniChart
{indent}  title="EDA Trend"
{indent}  values={{chartEntries.map((entry) => entry.eda)}}
{indent}  labels={{chartLabels}}
{indent}/>

{indent}<MiniChart
{indent}  title="HRV Trend (ms)"
{indent}  values={{chartEntries.map((entry) => entry.hrv)}}
{indent}  labels={{chartLabels}}
{indent}/>

{indent}<MiniChart
{indent}  title="Temperature Trend"
{indent}  values={{chartEntries.map((entry) => entry.temperature)}}
{indent}  labels={{chartLabels}}
{indent}/>

"""

new_source = source[:end] + extra_charts + source[end:]

# Create an additional backup before writing.
extra_backup = backup.with_name("App.jsx_before_trend_graph_edit")
shutil.copy2(app, extra_backup)

app.write_text(new_source, encoding="utf-8")

print("SUCCESS: Added EDA, HRV and Temperature trend charts.")
print(f"Backup created: {extra_backup}")
