
from pathlib import Path

p = Path(r"D:\StressSenseAI\frontend\src\App.jsx")
s = p.read_text(encoding="utf-8")

old = "heart_rate: Number(form.heartRate)"
new = "heartRate: Number(form.heartRate)"

old_sleep = "sleep_hours: Number(form.sleepHours)"
new_sleep = "sleepHours: Number(form.sleepHours)"

if old not in s or old_sleep not in s:
    print("ERROR: Expected payload fields not found. No changes made.")
else:
    backup = Path(
        r"D:\StressSenseAI_Backups\App.jsx_before_payload_fix"
    )
    backup.parent.mkdir(parents=True, exist_ok=True)
    backup.write_text(s, encoding="utf-8")

    s = s.replace(old, new, 1)
    s = s.replace(old_sleep, new_sleep, 1)
    p.write_text(s, encoding="utf-8")

    print("SUCCESS: Payload field names fixed.")
    print("Backup saved:", backup)
