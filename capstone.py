import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
from datetime import datetime


# ==============================================================
# CONFIGURATION
# ==============================================================

DATA_DIR = Path("data")
OUTPUT_DIR = Path("output")

OUTPUT_DIR.mkdir(exist_ok=True)


# ==============================================================
# OOP CLASSES
# ==============================================================

class MeterReading:
    def __init__(self, timestamp, kwh):
        self.timestamp = timestamp
        self.kwh = kwh


class Building:
    def __init__(self, name):
        self.name = name
        self.meter_readings = []  # list of MeterReading objects

    def add_reading(self, reading: MeterReading):
        self.meter_readings.append(reading)

    def calculate_total_consumption(self):
        return sum(r.kwh for r in self.meter_readings)

    def to_dataframe(self):
        data = {
            "timestamp": [r.timestamp for r in self.meter_readings],
            "kwh": [r.kwh for r in self.meter_readings],
            "building": [self.name] * len(self.meter_readings)
        }
        return pd.DataFrame(data)

    def generate_report(self):
        total = self.calculate_total_consumption()
        count = len(self.meter_readings)
        avg = total / count if count > 0 else 0

        report = [
            f"Building: {self.name}",
            f"Total Consumption (kWh): {total:.2f}",
            f"Average Consumption per Reading (kWh): {avg:.2f}",
            f"Total Number of Readings: {count}"
        ]
        return "\n".join(report)


class BuildingManager:
    def __init__(self):
        self.buildings = {}

    def get_or_create_building(self, name):
        if name not in self.buildings:
            self.buildings[name] = Building(name)
        return self.buildings[name]

    def load_from_dataframe(self, df: pd.DataFrame):
        for _, row in df.iterrows():
            building_name = row["building"]
            timestamp = row["timestamp"]
            kwh = row["kwh"]

            building = self.get_or_create_building(building_name)
            building.add_reading(MeterReading(timestamp, kwh))

    def building_summaries(self):
        rows = []
        for name, building in self.buildings.items():
            df_b = building.to_dataframe()
            rows.append({
                "building": name,
                "total_kwh": df_b["kwh"].sum(),
                "mean_kwh": df_b["kwh"].mean(),
                "min_kwh": df_b["kwh"].min(),
                "max_kwh": df_b["kwh"].max()
            })
        return pd.DataFrame(rows)


# ==============================================================
# DATA INGESTION & VALIDATION
# ==============================================================

def load_and_validate_data():
    all_frames = []

    print("Scanning data directory for CSV files...\n")

    if not DATA_DIR.exists():
        print("ERROR: 'data/' folder not found!")
        return pd.DataFrame()

    for csv_file in DATA_DIR.glob("*.csv"):
        print(f"📄 Reading file: {csv_file.name}")

        try:
            df = pd.read_csv(csv_file, on_bad_lines="skip")

            if "timestamp" not in df.columns or "kwh" not in df.columns:
                print(f"❌ Skipping {csv_file.name}: Missing required columns.\n")
                continue

            df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
            df = df.dropna(subset=["timestamp", "kwh"])

            df["building"] = csv_file.stem
            df["month"] = df["timestamp"].dt.to_period("M").astype(str)

            all_frames.append(df)

        except Exception as e:
            print(f"❌ Error reading {csv_file.name}: {e}")

    if not all_frames:
        print("No valid data found.")
        return pd.DataFrame()

    df_all = pd.concat(all_frames, ignore_index=True)
    print("✔ Data loaded successfully!\n")

    return df_all


# ==============================================================
# AGGREGATION LOGIC
# ==============================================================

def calculate_daily_totals(df):
    df = df.copy()
    df.set_index("timestamp", inplace=True)
    return df.groupby("building")["kwh"].resample("D").sum().reset_index()


def calculate_weekly_totals(df):
    df = df.copy()
    df.set_index("timestamp", inplace=True)
    return df.groupby("building")["kwh"].resample("W").sum().reset_index()


def building_summary(df):
    return df.groupby("building")["kwh"].agg(
        total_kwh="sum",
        mean_kwh="mean",
        min_kwh="min",
        max_kwh="max"
    ).reset_index()


# ==============================================================
# DASHBOARD VISUALIZATION
# ==============================================================

def create_dashboard(df, daily, weekly):
    if df.empty:
        print("No data available for plotting.")
        return

    fig, axes = plt.subplots(3, 1, figsize=(12, 16))
    fig.suptitle("Campus Energy-Use Dashboard", fontsize=18)

    # --- 1. Daily Trend ---
    ax = axes[0]
    for bname, group in daily.groupby("building"):
        ax.plot(group["timestamp"], group["kwh"], label=bname, marker="o")
    ax.set_title("Daily Energy Consumption")
    ax.set_ylabel("kWh")
    ax.legend()
    ax.grid(True)

    # --- 2. Weekly Avg Bar Chart ---
    ax = axes[1]
    weekly_avg = weekly.groupby("building")["kwh"].mean()
    ax.bar(weekly_avg.index, weekly_avg.values)
    ax.set_title("Weekly Average Consumption")
    ax.set_ylabel("kWh")

    # --- 3. Peak Hour Scatter Plot ---
    ax = axes[2]
    df2 = df.copy()
    df2["hour"] = df2["timestamp"].dt.hour
    ax.scatter(df2["hour"], df2["kwh"], alpha=0.7)
    ax.set_title("Peak Hour Consumption")
    ax.set_xlabel("Hour of Day")
    ax.set_ylabel("kWh")

    plt.tight_layout(rect=[0, 0, 1, 0.97])
    out_path = OUTPUT_DIR / "dashboard.png"
    plt.savefig(out_path)
    plt.close()
    print(f"📊 Dashboard saved as: {out_path}\n")


# ==============================================================
# SAVE OUTPUT FILES
# ==============================================================

def save_outputs(df_clean, summary_df, manager):
    clean_path = OUTPUT_DIR / "cleaned_energy_data.csv"
    df_clean.to_csv(clean_path, index=False)
    print(f"✔ Cleaned data saved: {clean_path}")

    summary_path = OUTPUT_DIR / "building_summary.csv"
    summary_df.to_csv(summary_path, index=False)
    print(f"✔ Building summary saved: {summary_path}")

    # ----- Executive Summary -----
    total_kwh = df_clean["kwh"].sum()
    highest_building = summary_df.loc[summary_df["total_kwh"].idxmax()]
    peak_row = df_clean.loc[df_clean["kwh"].idxmax()]

    summary_text = f"""
Campus Energy Consumption Summary
================================
Total Campus Consumption: {total_kwh:.2f} kWh

Highest Consuming Building:
  Building : {highest_building['building']}
  Total kWh: {highest_building['total_kwh']:.2f}

Peak Load:
  Building : {peak_row['building']}
  Time     : {peak_row['timestamp']}
  kWh      : {peak_row['kwh']:.2f}
"""

    summary_file = OUTPUT_DIR / "summary.txt"
    with open(summary_file, "w") as f:
        f.write(summary_text)

    print(f"📄 Summary report saved: {summary_file}")
    print(summary_text)


# ==============================================================
# MAIN EXECUTION FLOW
# ==============================================================

def main():
    print("\n===== CAMPUS ENERGY-USE DASHBOARD =====\n")

    df = load_and_validate_data()
    if df.empty:
        print("❌ No data found. Exiting...")
        return

    daily = calculate_daily_totals(df)
    weekly = calculate_weekly_totals(df)
    summary_df = building_summary(df)

    manager = BuildingManager()
    manager.load_from_dataframe(df)

    create_dashboard(df, daily, weekly)
    save_outputs(df, summary_df, manager)

    print("\n✔ All tasks completed successfully!\n")


if __name__ == "__main__":
    main()
