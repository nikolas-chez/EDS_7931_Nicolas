
from pathlib import Path

import numpy as np
import pandas as pd


# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

PRIMARY_DATASET = DATA_DIR / "NEC602_2024_cleaned.csv"
SENSITIVITY_DATASET = DATA_DIR / "NEC602_2024_sensitivity.csv"


def load_datasets():
    """Load the primary and sensitivity CASTNET datasets."""

    if not PRIMARY_DATASET.exists():
        raise FileNotFoundError(
            f"Primary dataset not found: {PRIMARY_DATASET}"
        )

    if not SENSITIVITY_DATASET.exists():
        raise FileNotFoundError(
            f"Sensitivity dataset not found: {SENSITIVITY_DATASET}"
        )

    primary = pd.read_csv(PRIMARY_DATASET)
    sensitivity = pd.read_csv(SENSITIVITY_DATASET)

    return primary, sensitivity

def validate_datasets(primary, sensitivity):
    """Check required columns, missing values, and dataset integrity."""

    required_primary = {
        "SITE_ID", "DATE_TIME", "DATE", "HOUR", "MONTH",
        "OZONE", "TEMPERATURE", "SOLAR_RADIATION",
        "RELATIVE_HUMIDITY"
    }

    required_sensitivity = required_primary | {"QA_CODE"}

    if not required_primary.issubset(primary.columns):
        raise ValueError("Primary dataset is missing required columns.")

    if not required_sensitivity.issubset(sensitivity.columns):
        raise ValueError("Sensitivity dataset is missing required columns.")

    if primary.empty or sensitivity.empty:
        raise ValueError("One or more datasets are empty.")

    if primary.isnull().any().any():
        raise ValueError("Primary dataset contains missing values.")

    if sensitivity.isnull().any().any():
        raise ValueError("Sensitivity dataset contains missing values.")

    if primary["SITE_ID"].nunique() != 1:
        raise ValueError("Primary dataset contains unexpected stations.")

    if not (primary["SITE_ID"] == "NEC602").all():
        raise ValueError("Primary dataset contains an unexpected station.")

    if not (primary["HOUR"].between(0, 23)).all():
        raise ValueError("Invalid hour values detected.")

    if not (primary["MONTH"].between(1, 12)).all():
        raise ValueError("Invalid month values detected.")

    return {
        "primary_records": len(primary),
        "sensitivity_records": len(sensitivity),
        "primary_missing_values": int(primary.isnull().sum().sum()),
        "sensitivity_missing_values": int(sensitivity.isnull().sum().sum()),
        "station": "NEC602",
        "status": "Validated"
    }

def standardize_datasets(primary, sensitivity):
    """Standardize dates and numerical columns without changing source files."""

    primary = primary.copy()
    sensitivity = sensitivity.copy()

    numeric_columns = [
        "OZONE",
        "TEMPERATURE",
        "SOLAR_RADIATION",
        "RELATIVE_HUMIDITY"
    ]

    # Standardize date and time
    for dataset in [primary, sensitivity]:
        dataset["DATE_TIME"] = pd.to_datetime(
            dataset["DATE_TIME"],
            errors="coerce"
        )

        if dataset["DATE_TIME"].isna().any():
            raise ValueError("Invalid date or time values detected.")

        # Standardize numerical measurements
        for column in numeric_columns:
            dataset[column] = pd.to_numeric(
                dataset[column],
                errors="coerce"
            )

        if dataset[numeric_columns].isna().any().any():
            raise ValueError("Invalid numerical measurements detected.")

        # Standardize time-based fields
        dataset["DATE"] = dataset["DATE_TIME"].dt.date
        dataset["HOUR"] = dataset["DATE_TIME"].dt.hour
        dataset["MONTH"] = dataset["DATE_TIME"].dt.month

    sensitivity["QA_CODE"] = sensitivity["QA_CODE"].astype("string")

    return primary, sensitivity

def filter_datasets(primary, sensitivity):
    """Apply the approved station, period, and QA-level filters."""

    primary_filtered = primary[
        (primary["SITE_ID"] == "NEC602") &
        (primary["DATE_TIME"].dt.year == 2024)
    ].copy()

    sensitivity_filtered = sensitivity[
        (sensitivity["SITE_ID"] == "NEC602") &
        (sensitivity["DATE_TIME"].dt.year == 2024) &
        (sensitivity["QA_CODE"].isin(["1", "3"]))
    ].copy()

    if primary_filtered.empty or sensitivity_filtered.empty:
        raise ValueError("Filtering produced an empty dataset.")

    return primary_filtered, sensitivity_filtered

def clean_datasets(primary, sensitivity):
    """Remove duplicate or physically invalid records and flag ozone outliers."""

    primary = primary.copy()
    sensitivity = sensitivity.copy()

    def clean_one(dataset):
        original_count = len(dataset)

        # Remove duplicate station-hour records
        dataset = dataset.drop_duplicates(
            subset=["SITE_ID", "DATE_TIME"]
        ).copy()

        # Remove physically invalid measurements
        valid = (
            (dataset["OZONE"] >= 0) &
            (dataset["SOLAR_RADIATION"] >= 0) &
            (dataset["RELATIVE_HUMIDITY"].between(0, 100))
        )

        dataset = dataset.loc[valid].copy()

        # Flag possible ozone outliers using the IQR method
        q1 = dataset["OZONE"].quantile(0.25)
        q3 = dataset["OZONE"].quantile(0.75)
        iqr = q3 - q1

        lower_limit = q1 - (1.5 * iqr)
        upper_limit = q3 + (1.5 * iqr)

        dataset["OZONE_OUTLIER"] = (
            (dataset["OZONE"] < lower_limit) |
            (dataset["OZONE"] > upper_limit)
        )

        return dataset, {
            "original_records": original_count,
            "cleaned_records": len(dataset),
            "removed_records": original_count - len(dataset),
            "flagged_outliers": int(dataset["OZONE_OUTLIER"].sum())
        }

    primary, primary_report = clean_one(primary)
    sensitivity, sensitivity_report = clean_one(sensitivity)

    return primary, sensitivity, {
        "primary": primary_report,
        "sensitivity": sensitivity_report
    }

def analyze_datasets(primary, sensitivity):
    """Calculate descriptive statistics and ozone pattern comparisons."""

    def describe(dataset):
        results = {}

        for column in [
            "OZONE",
            "TEMPERATURE",
            "SOLAR_RADIATION",
            "RELATIVE_HUMIDITY"
        ]:
            values = dataset[column].to_numpy(dtype=float)

            results[column] = {
                "count": int(len(values)),
                "mean": round(float(np.mean(values)), 2),
                "median": round(float(np.median(values)), 2),
                "std": round(float(np.std(values, ddof=1)), 2),
                "variance": round(float(np.var(values, ddof=1)), 2),
                "minimum": round(float(np.min(values)), 2),
                "maximum": round(float(np.max(values)), 2)
            }

        return results

    # Hourly ozone profile using primary dataset
    hourly = (
        primary.groupby("HOUR")["OZONE"]
        .agg(["count", "mean", "median", "std"])
        .round(2)
        .reset_index()
        .to_dict(orient="records")
    )

    # Monthly ozone profile using sensitivity dataset
    monthly = (
        sensitivity.groupby("MONTH")["OZONE"]
        .agg(["count", "mean", "median", "std"])
        .round(2)
        .reset_index()
        .to_dict(orient="records")
    )

    # Compare observations with and without measured sunlight
    primary["LIGHT_CONDITION"] = np.where(
        primary["SOLAR_RADIATION"] > 0,
        "Sunlit",
        "No measured sunlight"
    )

    sunlight = (
        primary.groupby("LIGHT_CONDITION")["OZONE"]
        .agg(["count", "mean", "median", "std"])
        .round(2)
        .reset_index()
        .to_dict(orient="records")
    )

    # Pearson correlation coefficients
    correlations = (
        primary[
            ["OZONE", "TEMPERATURE", "SOLAR_RADIATION",
             "RELATIVE_HUMIDITY"]
        ]
        .corr(method="pearson")
        .round(3)
        .to_dict()
    )

    return {
        "primary_statistics": describe(primary),
        "sensitivity_statistics": describe(sensitivity),
        "hourly_profile": hourly,
        "monthly_profile": monthly,
        "sunlight_comparison": sunlight,
        "correlations": correlations,
        "primary_records": len(primary),
        "sensitivity_records": len(sensitivity),
        "primary_outliers_flagged": int(
            primary["OZONE_OUTLIER"].sum()
        ),
        "sensitivity_outliers_flagged": int(
            sensitivity["OZONE_OUTLIER"].sum()
        )
    }

def run_research_pipeline():
    """Execute the complete ENV-03 research data pipeline."""

    # 1. Load
    primary, sensitivity = load_datasets()

    # 2. Validate
    validation_report = validate_datasets(
        primary, sensitivity
    )

    # 3. Standardize
    primary, sensitivity = standardize_datasets(
        primary, sensitivity
    )

    # 4. Filter
    primary, sensitivity = filter_datasets(
        primary, sensitivity
    )

    # 5. Clean
    primary, sensitivity, cleaning_report = clean_datasets(
        primary, sensitivity
    )

    # 6. Analyze
    analysis_report = analyze_datasets(
        primary, sensitivity
    )

    return {
        "topic_id": "ENV-03",
        "title": "Diurnal Ozone Cycles",
        "station": "NEC602",
        "validation": validation_report,
        "cleaning": cleaning_report,
        "analysis": analysis_report,
        "primary": primary,
        "sensitivity": sensitivity,
        "status": "Analysis completed successfully"
    }