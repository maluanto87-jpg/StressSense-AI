
import os
import numpy as np
import pandas as pd

DATA_DIR = r"D:\StressSenseAI\data\S2_E4"
OUTPUT_FILE = r"D:\StressSenseAI\data\training_features.csv"

# Approximate questionnaire timings in minutes.
BASELINE = (7.08, 26.32)
STRESS = (39.55, 50.30)

WINDOW_SECONDS = 10


def load_sensor(filename):
    path = os.path.join(DATA_DIR, filename)

    header = pd.read_csv(path, header=None, nrows=2)
    start_time = float(header.iloc[0, 0])
    rate = float(header.iloc[1, 0])

    values = pd.read_csv(
        path, header=None, skiprows=2
    ).apply(pd.to_numeric, errors="coerce")

    return start_time, rate, values


def get_values(values, start, rate, col, left, right):
    # Convert each window's absolute time to sensor row indices.
    first = max(0, int(np.floor((left - start) * rate)))
    last = min(
        len(values),
        int(np.floor((right - start) * rate))
    )

    if last <= first:
        return np.array([])

    arr = values.iloc[first:last, col].to_numpy(dtype=float)
    arr = arr[np.isfinite(arr)]

    return arr


def features(arr, prefix):
    if len(arr) == 0:
        return {}

    return {
        f"{prefix}_mean": float(np.mean(arr)),
        f"{prefix}_std": float(np.std(arr)),
        f"{prefix}_min": float(np.min(arr)),
        f"{prefix}_max": float(np.max(arr)),
    }


def main():
    eda_start, eda_rate, eda = load_sensor("EDA.csv")
    temp_start, temp_rate, temp = load_sensor("TEMP.csv")
    hr_start, hr_rate, hr = load_sensor("HR.csv")

    # Keep only plausible readings; do not invent replacements.
    eda = eda.where(eda >= 0)
    temp = temp.where((temp >= 0) & (temp <= 50))
    hr = hr.where((hr >= 30) & (hr <= 220))

    session_start = min(eda_start, temp_start, hr_start)
    session_end = max(
        eda_start + len(eda) / eda_rate,
        temp_start + len(temp) / temp_rate,
        hr_start + len(hr) / hr_rate
    )

    rows = []
    step = WINDOW_SECONDS

    for left in np.arange(
        session_start,
        session_end - step,
        step
    ):
        right = left + step
        minute_left = (left - session_start) / 60
        minute_right = (right - session_start) / 60

        label = None

        if (
            minute_left >= BASELINE[0]
            and minute_right <= BASELINE[1]
        ):
            label = 0
        elif (
            minute_left >= STRESS[0]
            and minute_right <= STRESS[1]
        ):
            label = 1

        # Keep only windows inside the selected periods.
        if label is None:
            continue

        e = get_values(
            eda, eda_start, eda_rate, 0, left, right
        )
        t = get_values(
            temp, temp_start, temp_rate, 0, left, right
        )
        h = get_values(
            hr, hr_start, hr_rate, 0, left, right
        )

        # Skip windows with missing readings from any sensor.
        if min(len(e), len(t), len(h)) == 0:
            continue

        row = {}
        row.update(features(e, "eda"))
        row.update(features(t, "temp"))
        row.update(features(h, "hr"))
        row["label"] = label
        rows.append(row)

    if not rows:
        print("No labelled windows were created.")
        return

    df = pd.DataFrame(rows)
    df = df.replace([np.inf, -np.inf], np.nan).dropna()

    df.to_csv(OUTPUT_FILE, index=False)

    print("\nDataset preparation completed.")
    print("Output:", OUTPUT_FILE)
    print("Total windows:", len(df))
    print("\nLabel counts:")
    print(df["label"].value_counts().sort_index())
    print("\nFeatures:")
    print(list(df.columns))
    print(
        "\nLabel 0 = provisional baseline; "
        "label 1 = provisional TSST stress period."
    )
    print("This script prepares data only; it does not train a model.")


if __name__ == "__main__":
    main()
