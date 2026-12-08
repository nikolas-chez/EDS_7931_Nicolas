
from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import numpy as np


# ==========================================
# PROJECT DIRECTORIES
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "static" / "images" / "graphs"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# ENV-03 VISUAL IDENTITY
# ==========================================

NAVY = "#142B3B"
TEAL = "#168C8C"
AMBER = "#E6A23C"
LIGHT = "#EAF1F4"

plt.rcParams.update({
    "figure.facecolor": LIGHT,
    "axes.facecolor": LIGHT,
    "axes.edgecolor": NAVY,
    "axes.labelcolor": NAVY,
    "text.color": NAVY,
    "xtick.color": NAVY,
    "ytick.color": NAVY,
    "font.family": "DejaVu Sans",
    "axes.titleweight": "bold",
    "figure.dpi": 120
})


# ==========================================
# GRAPH 1: HOURLY OZONE PROFILE
# ==========================================

def generate_hourly_graph(primary):

    hourly = primary.groupby("HOUR")["OZONE"].mean()

    fig, ax = plt.subplots(figsize=(10, 5))

    ax.plot(
        hourly.index,
        hourly.values,
        color=TEAL,
        linewidth=2.5,
        marker="o"
    )

    ax.set_title("Diurnal Ozone Profile — NEC602 (2024)")
    ax.set_xlabel("Hour of Day")
    ax.set_ylabel("Mean Ozone Concentration (ppb)")
    ax.set_xticks(range(24))
    ax.grid(alpha=0.25)

    fig.tight_layout()

    path = OUTPUT_DIR / "01_hourly_ozone_profile.png"

    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)

    return str(path)


# ==========================================
# GRAPH 2: MONTHLY OZONE VARIATION
# ==========================================

def generate_monthly_graph(sensitivity):

    monthly = sensitivity.groupby("MONTH")["OZONE"].mean()

    fig, ax = plt.subplots(figsize=(10, 5))

    ax.bar(
        monthly.index,
        monthly.values,
        color=TEAL,
        edgecolor=NAVY,
        linewidth=0.6
    )

    ax.set_title("Monthly Ozone Variation — NEC602 (2024)")
    ax.set_xlabel("Month")
    ax.set_ylabel("Mean Ozone Concentration (ppb)")
    ax.set_xticks(range(1, 13))
    ax.grid(axis="y", alpha=0.25)

    fig.tight_layout()

    path = OUTPUT_DIR / "02_monthly_ozone_variation.png"

    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)

    return str(path)


# ==========================================
# GRAPH 3: SUNLIGHT COMPARISON
# ==========================================

def generate_sunlight_graph(primary):

    primary = primary.copy()

    primary["LIGHT_CONDITION"] = np.where(
        primary["SOLAR_RADIATION"] > 0,
        "Sunlit",
        "No measured sunlight"
    )

    groups = [
        primary.loc[
            primary["LIGHT_CONDITION"] == "No measured sunlight",
            "OZONE"
        ],
        primary.loc[
            primary["LIGHT_CONDITION"] == "Sunlit",
            "OZONE"
        ]
    ]

    fig, ax = plt.subplots(figsize=(8, 5))

    box = ax.boxplot(
        groups,
        tick_labels=[
            "No measured sunlight",
            "Sunlit"
        ],
        patch_artist=True
    )

    for patch, color in zip(
        box["boxes"],
        [NAVY, AMBER]
    ):
        patch.set_facecolor(color)

    ax.set_title("Ozone Levels by Sunlight Condition")
    ax.set_ylabel("Ozone Concentration (ppb)")
    ax.grid(axis="y", alpha=0.25)

    fig.tight_layout()

    path = OUTPUT_DIR / "03_sunlit_comparison.png"

    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)

    return str(path)


# ==========================================
# GRAPH 4: OZONE VS TEMPERATURE
# ==========================================

def generate_temperature_graph(primary):

    x = primary["TEMPERATURE"].to_numpy(dtype=float)
    y = primary["OZONE"].to_numpy(dtype=float)

    slope, intercept = np.polyfit(x, y, 1)

    trend_x = np.linspace(
        x.min(),
        x.max(),
        100
    )

    trend_y = slope * trend_x + intercept

    fig, ax = plt.subplots(figsize=(9, 5))

    ax.scatter(
        x,
        y,
        alpha=0.25,
        s=12,
        color=TEAL,
        edgecolors="none"
    )

    ax.plot(
        trend_x,
        trend_y,
        color=AMBER,
        linewidth=2.5,
        label="Linear trend"
    )

    correlation = np.corrcoef(x, y)[0, 1]

    ax.set_title(
        f"Ozone vs. Temperature (Pearson r = {correlation:.3f})"
    )

    ax.set_xlabel("Temperature (°C)")
    ax.set_ylabel("Ozone Concentration (ppb)")

    ax.legend()
    ax.grid(alpha=0.2)

    fig.tight_layout()

    path = OUTPUT_DIR / "04_ozone_vs_temperature.png"

    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)

    return str(path)


# ==========================================
# GENERATE ALL FOUR GRAPHS
# ==========================================

def generate_all_graphs(primary, sensitivity):

    generated_files = []

    generated_files.append(
        generate_hourly_graph(primary)
    )

    generated_files.append(
        generate_monthly_graph(sensitivity)
    )

    generated_files.append(
        generate_sunlight_graph(primary)
    )

    generated_files.append(
        generate_temperature_graph(primary)
    )

    return generated_files