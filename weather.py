import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# --------------------------------------------------------
# 1. Load Data
# --------------------------------------------------------
def load_data(filename="weather.csv"):
    try:
        df = pd.read_csv(filename)
        print("Data Loaded Successfully!\n")
        return df
    except FileNotFoundError:
        print("Error: weather.csv not found!")
        exit()


# --------------------------------------------------------
# 2. Clean & Process Data
# --------------------------------------------------------
def clean_data(df):
    print("Cleaning Data...")

    # Remove missing values
    df = df.dropna()

    # Convert Date column to datetime
    df['Date'] = pd.to_datetime(df['Date'])

    # Keep relevant columns
    df = df[['Date', 'Temperature', 'Humidity', 'Rainfall']]

    # Extract month for grouping
    df['Month'] = df['Date'].dt.month

    print("Cleaning Complete!\n")
    return df


# --------------------------------------------------------
# 3. Statistical Analysis
# --------------------------------------------------------
def statistical_analysis(df):
    print("----- Statistical Analysis -----\n")

    print(f"Mean Temperature: {np.mean(df['Temperature']):.2f}")
    print(f"Min Temperature : {np.min(df['Temperature']):.2f}")
    print(f"Max Temperature : {np.max(df['Temperature']):.2f}")
    print(f"Std Temperature : {np.std(df['Temperature']):.2f}\n")

    print(f"Mean Humidity: {np.mean(df['Humidity']):.2f}")
    print(f"Total Rainfall: {np.sum(df['Rainfall']):.2f}\n")


# --------------------------------------------------------
# 4. Visualizations
# --------------------------------------------------------
def create_visualizations(df):
    print("Generating Visualizations...")

    # --- Line Chart: Daily Temperature ---
    plt.figure(figsize=(10, 5))
    plt.plot(df['Date'], df['Temperature'])
    plt.title("Daily Temperature Over Time")
    plt.xlabel("Date")
    plt.ylabel("Temperature")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

    # --- Bar Chart: Monthly Rainfall ---
    monthly_rainfall = df.groupby('Month')['Rainfall'].sum()

    plt.figure(figsize=(8, 5))
    plt.bar(monthly_rainfall.index, monthly_rainfall.values)
    plt.title("Total Monthly Rainfall")
    plt.xlabel("Month")
    plt.ylabel("Rainfall")
    plt.tight_layout()
    plt.show()

    # --- Scatter Plot: Humidity vs Temperature ---
    plt.figure(figsize=(7, 5))
    plt.scatter(df['Temperature'], df['Humidity'])
    plt.title("Humidity vs Temperature")
    plt.xlabel("Temperature")
    plt.ylabel("Humidity")
    plt.tight_layout()
    plt.show()

    # --- Combined Figure (Subplots) ---
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))

    axes[0, 0].plot(df['Date'], df['Temperature'])
    axes[0, 0].set_title("Daily Temperature")

    axes[0, 1].scatter(df['Temperature'], df['Humidity'])
    axes[0, 1].set_title("Humidity vs Temperature")

    axes[1, 0].bar(monthly_rainfall.index, monthly_rainfall.values)
    axes[1, 0].set_title("Monthly Rainfall")

    axes[1, 1].plot(df['Date'], df['Humidity'])
    axes[1, 1].set_title("Daily Humidity")

    plt.tight_layout()
    plt.show()

    print("All Visualizations Completed!\n")


# --------------------------------------------------------
# 5. Grouping & Aggregation
# --------------------------------------------------------
def grouping_and_aggregation(df):
    print("----- Monthly Summary -----\n")

    monthly_summary = df.groupby('Month').agg({
        'Temperature': 'mean',
        'Humidity': 'mean',
        'Rainfall': 'sum'
    })

    print(monthly_summary, "\n")
    return monthly_summary


# --------------------------------------------------------
# 6. Export Cleaned Data
# --------------------------------------------------------
def export_cleaned_data(df, filename="cleaned_weather_data.csv"):
    df.to_csv(filename, index=False)
    print(f"Cleaned Data Exported to {filename}\n")


# --------------------------------------------------------
# MAIN FUNCTION
# --------------------------------------------------------
def main():
    print("\n===== Weather Data Visualizer =====\n")

    df = load_data()
    df = clean_data(df)

    statistical_analysis(df)
    create_visualizations(df)
    grouping_and_aggregation(df)
    export_cleaned_data(df)

    print("===== Project Completed Successfully =====\n")


main()
