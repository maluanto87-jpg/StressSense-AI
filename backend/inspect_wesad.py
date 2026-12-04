
from pathlib import Path

participant = Path(
    r"C:\Users\DELL\Downloads\WESAD (1)\WESAD\S2"
)

print("WESAD participant folder:", participant)
print("\nFiles found:")

for file in participant.iterdir():
    if file.is_file():
        print(f"{file.name}: {file.stat().st_size / (1024 * 1024):.2f} MB")

readme = participant / "S2_readme.txt"

if readme.exists():
    print("\nREADME found successfully.")

print("\nInspection complete. No large dataset was loaded.")
