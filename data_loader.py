# ============================================================
# TOURISM RECOMMENDATION SYSTEM
# MODULE: DATA LOADER
# ============================================================

import pandas as pd
import streamlit as st

from pathlib import Path


# ============================================================
# DIRECTORY CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "dataset"


# ============================================================
# DATASET FILES
# ============================================================

DATASET_FILES = {

    "destinations": "destinations.csv",

    "attractions": "attractions.csv",

    "weather": "monthly_weather.csv",

    "travel_costs": "travel_costs.csv",

    "accommodation": "accommodation_estimates.csv",

    "activities": "activities.csv",

    "reviews": "sample_reviews_synthetic.csv",

    "transport": "transport_access.csv",

    "categories": "destination_categories.csv",

    "comparison_scores": "destination_comparison_scores.csv"

}


# ============================================================
# LOAD SINGLE DATASET
# ============================================================

def load_csv(filename):

    file_path = DATA_DIR / filename

    if not file_path.exists():

        raise FileNotFoundError(
            f"Dataset not found: {file_path}"
        )

    try:

        df = pd.read_csv(file_path)

        return df

    except Exception as error:

        raise ValueError(
            f"Unable to load {filename}: {error}"
        )


# ============================================================
# LOAD ALL DATASETS
# ============================================================

@st.cache_data(show_spinner=False)
def load_all_data():

    datasets = {}

    for key, filename in DATASET_FILES.items():

        datasets[key] = load_csv(filename)

    return datasets


# ============================================================
# INDIVIDUAL DATASET ACCESS
# ============================================================

def load_destinations():

    return load_csv("destinations.csv")


def load_attractions():

    return load_csv("attractions.csv")


def load_weather():

    return load_csv("monthly_weather.csv")


def load_travel_costs():

    return load_csv("travel_costs.csv")


def load_accommodation():

    return load_csv("accommodation_estimates.csv")


def load_activities():

    return load_csv("activities.csv")


def load_reviews():

    return load_csv("sample_reviews_synthetic.csv")


def load_transport():

    return load_csv("transport_access.csv")


def load_categories():

    return load_csv("destination_categories.csv")


def load_comparison_scores():

    return load_csv("destination_comparison_scores.csv")


# ============================================================
# DATASET VALIDATION
# ============================================================

def validate_datasets(datasets):

    validation_results = {}

    for name, df in datasets.items():

        validation_results[name] = {

            "rows": len(df),

            "columns": len(df.columns),

            "missing_values": int(
                df.isnull().sum().sum()
            ),

            "status": "Available" if not df.empty else "Empty"

        }

    return pd.DataFrame(validation_results).T


# ============================================================
# DISPLAY DATASET STATUS
# ============================================================

def display_dataset_status(datasets):

    st.subheader("Dataset Information")

    validation_df = validate_datasets(datasets)

    st.dataframe(
        validation_df,
        use_container_width=True
    )