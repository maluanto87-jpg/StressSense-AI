
from pathlib import Path
import shutil

p = Path("App.jsx")
s = p.read_text(encoding="utf-8")

anchor = '''        <MiniChart
          title="?? Wellness Score Trend"
          values={chartValues}
          labels={chartLabels}
        />'''

if anchor not in s:
    print("Chart text not matched. App.jsx was not changed.")
else:
    addition = anchor + '''

        <MiniChart
          title="Heart Rate Trend (bpm)"
          values={chartEntries.map((entry) => safeNumber(entry.heartRate))}
          labels={chartLabels}
        />

        <MiniChart
          title="Sleep Hours Trend"
          values={chartEntries.map((entry) => safeNumber(entry.sleepHours))}
          labels={chartLabels}
        />'''

    shutil.copy2(p, "App.jsx.before_extra_graphs")
    p.write_text(s.replace(anchor, addition, 1), encoding="utf-8")
    print("SUCCESS: Added two graphs. Backup created.")
