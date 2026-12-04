import os
import pandas as pd

folder = r"D:\StressSenseAI\data\S2_E4"

for name in ["EDA", "TEMP", "HR"]:
    path = os.path.join(folder, f"{name}.csv")

    print(f"\n{'=' * 35}")
    print(name)
    print("First 8 raw rows:")

    df = pd.read_csv(path, header=None, nrows=8)
    print(df.to_string(index=False, header=False))

    print("Total rows:", sum(1 for _ in open(path, "r", encoding="utf-8")))

print("\nInspection complete.")