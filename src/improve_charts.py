
from pathlib import Path
import shutil

app = Path(r"D:\StressSenseAI\frontend\src\App.jsx")
backup_dir = Path(r"D:\StressSenseAI_Backups")

if not app.exists():
    raise SystemExit("ERROR: App.jsx not found.")

source = app.read_text(encoding="utf-8")

start_marker = "function MiniChart("
end_marker = "\nfunction VideoPlayer("

start = source.find(start_marker)
end = source.find(end_marker, start)

if start < 0 or end < 0:
    raise SystemExit("ERROR: MiniChart boundaries not found. No changes made.")

new_function = '''function MiniChart({ values = [], labels = [], title = "Trend" }) {
  const parsedValues = values.map((value) => {
    if (value === null || value === undefined || value === "") {
      return null;
    }

    const number = Number(value);
    return Number.isFinite(number) ? number : null;
  });

  const validValues = parsedValues.filter((value) => value !== null);
  const hasData = validValues.length > 0;

  const dataMin = hasData ? Math.min(...validValues) : 0;
  const dataMax = hasData ? Math.max(...validValues) : 1;

  // Give constant values a visible bar without forcing every chart to 0-100.
  const padding = dataMax === dataMin
    ? Math.max(Math.abs(dataMax) * 0.1, 1)
    : (dataMax - dataMin) * 0.15;

  const minValue = Math.max(0, dataMin - padding);
  const maxValue = dataMax + padding;
  const range = maxValue - minValue || 1;

  return (
    <section className="panel chart-panel">
      <h3>{title}</h3>

      {!hasData ? (
        <p className="muted">
          No data available for this input yet. Complete a stress check to
          start building this chart.
        </p>
      ) : (
        <>
          <p className="muted">
            Showing {validValues.length} available reading(s).
          </p>

          <div className="mini-chart">
            {parsedValues.map((value, index) => {
              const height = value === null
                ? 0
                : Math.max(5, ((value - minValue) / range) * 100);

              return (
                <div
                  className="chart-column"
                  key={`${labels[index] ?? "check"}-${index}`}
                >
                  <span className="chart-value">
                    {value === null ? "—" : Number(value.toFixed(2))}
                  </span>

                  <div className="chart-bar-track">
                    {value !== null && (
                      <div
                        className="chart-bar"
                        style={{ height: `${height}%` }}
                        title={`${title}: ${Number(value.toFixed(2))}`}
                      />
                    )}
                  </div>

                  <span className="chart-label">
                    {labels[index] ?? `Check ${index + 1}`}
                  </span>
                </div>
              );
            })}
          </div>
        </>
      )}
    </section>
  );
}
'''

backup_dir.mkdir(parents=True, exist_ok=True)
backup = backup_dir / "App.jsx_before_chart_scaling"
shutil.copy2(app, backup)

updated = source[:start] + new_function + source[end:]
app.write_text(updated, encoding="utf-8")

print("SUCCESS: Chart scaling and missing-value handling updated.")
print(f"Backup created: {backup}")
