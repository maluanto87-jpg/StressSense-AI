import pandas as pd

folder = r"D:\StressSenseAI\data\S2_E4"

for name in ["EDA", "TEMP", "HR"]:
    path = f"{folder}\\{name}.csv"

    df = pd.read_csv(path, header=None, nrows=2)

    start_timestamp = float(df.iloc[0, 0])
    sample_rate = float(df.iloc[1, 0])

    print(f"\n{name}")
    print("Start timestamp:", start_timestamp)
    print("Sampling rate:", sample_rate, "Hz")

    data = pd.read_csv(path, header=None, skiprows=2)
    duration_seconds = len(data) / sample_rate

    print("Number of readings:", len(data))
    print("Approx duration:", round(duration_seconds / 60, 2), "minutes")

print("\nTimestamp check completed.")