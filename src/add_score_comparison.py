
from pathlib import Path
import shutil

app = Path(r"D:\StressSenseAI\frontend\src\App.jsx")
backup_dir = Path(r"D:\StressSenseAI_Backups")

source = app.read_text(encoding="utf-8")

anchor = '''  const chartValues = chartEntries.map((entry) => getScore(entry));'''

addition = '''
  const scoreComparison = (() => {
    const validHistory = [...history]
      .filter((entry) => getScore(entry) !== null)
      .sort(
        (a, b) =>
          new Date(b.timestamp).getTime() -
          new Date(a.timestamp).getTime()
      );

    if (validHistory.length < 2) return null;

    const latestScore = getScore(validHistory[0]);
    const previousScore = getScore(validHistory[1]);
    const difference = latestScore - previousScore;

    return {
      latestScore,
      previousScore,
      difference,
      direction:
        difference > 0 ? "up" : difference < 0 ? "down" : "same",
    };
  })();
'''

if source.count(anchor) != 1:
    raise SystemExit("ERROR: Expected chartValues anchor not found exactly once. No changes made.")

if "const scoreComparison = (() => {" in source:
    raise SystemExit("Score comparison logic already exists. No changes made.")

backup_dir.mkdir(parents=True, exist_ok=True)
backup = backup_dir / "App.jsx_before_score_comparison"
shutil.copy2(app, backup)

source = source.replace(anchor, anchor + addition, 1)
app.write_text(source, encoding="utf-8")

print("SUCCESS: Score comparison logic added.")
print(f"Backup created: {backup}")
