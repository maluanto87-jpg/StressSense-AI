
from pathlib import Path
import shutil
import re

app_file = Path(r"D:\StressSenseAI\frontend\src\App.jsx")
backup_file = app_file.with_name("App.jsx.before_score_update")

if not app_file.exists():
    print("ERROR: App.jsx not found. No changes made.")
    raise SystemExit(1)

source = app_file.read_text(encoding="utf-8")

pattern = r"function getWellnessScore\(values\)\s*\{.*?\n\}"

replacement = '''function getWellnessScore(values) {
  const feelingScores = {
    Calm: 0,
    Good: 0,
    Okay: 5,
    Tired: 12,
    Tense: 25,
    Overwhelmed: 35,
  };

  let score = feelingScores[values.feeling] ?? 5;

  const sleep = Number(values.sleepHours);
  const heartRate = Number(values.heartRate);
  const activity = values.activity ?? "Light activity";

  if (Number.isFinite(sleep) && sleep >= 0 && sleep <= 24) {
    if (sleep < 5) {
      score += 15;
    } else if (sleep < 7) {
      score += 8;
    }
  }

  const isActive =
    activity === "Walking" || activity === "Exercise";

  if (
    !isActive &&
    Number.isFinite(heartRate) &&
    heartRate >= 30 &&
    heartRate <= 220
  ) {
    if (heartRate >= 100) {
      score += 30;
    } else if (heartRate >= 95) {
      score += 15;
    } else if (heartRate >= 85) {
      score += 8;
    }
  }

  return Math.round(Math.max(0, Math.min(100, score)));
}'''

updated, count = re.subn(pattern, lambda _: replacement, source, count=1, flags=re.S)

if count != 1:
    print("ERROR: Expected function not found exactly once.")
    print("No changes made.")
    raise SystemExit(1)

if not backup_file.exists():
    shutil.copy2(app_file, backup_file)

app_file.write_text(updated, encoding="utf-8")
print("SUCCESS: Wellness score function updated.")
print("Backup:", backup_file)
print("Original website sections preserved.")
