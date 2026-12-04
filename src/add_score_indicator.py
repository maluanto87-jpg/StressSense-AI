
from pathlib import Path
import shutil

app = Path(r"D:\StressSenseAI\frontend\src\App.jsx")
backup_dir = Path(r"D:\StressSenseAI_Backups")

source = app.read_text(encoding="utf-8")

anchor = '''              <div className="result-score">'''

indicator = '''              {scoreComparison ? (
                <div className="panel" style={{ marginBottom: "16px" }}>
                  <p className="eyebrow">SCORE COMPARISON</p>
                  <div style={{
                    display: "flex",
                    justifyContent: "space-between",
                    gap: "12px",
                    flexWrap: "wrap"
                  }}>
                    <div>
                      <span>Previous check</span>
                      <h3>{scoreComparison.previousScore}%</h3>
                    </div>
                    <div>
                      <span>Latest saved check</span>
                      <h3>{scoreComparison.latestScore}%</h3>
                    </div>
                    <div>
                      <span>
                        {scoreComparison.direction === "up"
                          ? "↑ Increased"
                          : scoreComparison.direction === "down"
                            ? "↓ Decreased"
                            : "→ No change"}
                      </span>
                      <h3>
                        {scoreComparison.difference > 0 ? "+" : ""}
                        {scoreComparison.difference} points
                      </h3>
                    </div>
                  </div>
                  <p className="small-note">
                    This compares your two latest saved app scores. A change
                    is not a medical assessment or proof that stress changed.
                  </p>
                </div>
              ) : (
                <p className="small-note">
                  Complete one more stress check to compare your score with
                  your previous check.
                </p>
              )}

'''

if source.count(anchor) != 1:
    raise SystemExit("ERROR: Result score anchor not found exactly once. No changes made.")

if "SCORE COMPARISON" in source:
    raise SystemExit("Score indicator already exists. No changes made.")

backup_dir.mkdir(parents=True, exist_ok=True)
backup = backup_dir / "App.jsx_before_score_indicator"
shutil.copy2(app, backup)

app.write_text(source.replace(anchor, indicator + anchor, 1), encoding="utf-8")

print("SUCCESS: Score comparison indicator added.")
print(f"Backup created: {backup}")
