from pathlib import Path
import shutil

p = Path("App.jsx")
s = p.read_text(encoding="utf-8")

anchor = """          values={chartValues}
          labels={chartLabels}
        />"""

if anchor not in s:
    print("Chart anchor not found. No changes made.")
else:
    addition = anchor + """

        <MiniChart
          title="Heart Rate Trend (bpm)"
          values={chartEntries.map((entry) => safeNumber(entry.heartRate))}
          labels={chartLabels}
        />

        <MiniChart
          title="Sleep Hours Trend"
          values={chartEntries.map((entry) => safeNumber(entry.sleepHours))}
          labels={chartLabels}
        />"""

    if "Heart Rate Trend (bpm)" in s:
        print("Extra graphs already exist. No changes made.")
    else:
        shutil.copy2(p, "App.jsx.before_extra_graphs")
        p.write_text(s.replace(anchor, addition, 1), encoding="utf-8")
        print("SUCCESS: Two graphs added. Backup created.")