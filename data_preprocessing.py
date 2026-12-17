# ============================================================
# TOURISM RECOMMENDATION SYSTEM
# MODULE: DATA PREPROCESSING
# ============================================================

import pandas as pd
import numpy as np


# ============================================================
# CLEAN DESTINATION DATA
# ============================================================

def clean_destination_data(df):

    df = df.copy()

    df.columns = df.columns.str.strip()

    df = df.drop_duplicates(
        subset=["destination_id"]
    )

    numeric_columns = [

        "average_rating_5",

        "popularity_index_100",

        "average_daily_budget_usd",

        "scenic_score_10",

        "heritage_score_10",

        "food_score_10",

        "adventure_score_10",

        "family_friendly_score_10",

        "safety_perception_score_10"

    ]

    for column in numeric_columns:

        if column in df.columns:

            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

            df[column] = df[column].fillna(
                df[column].median()
            )

    return df


# ============================================================
# CLEAN WEATHER DATA
# ============================================================

def clean_weather_data(df):

    df = df.copy()

    df = df.drop_duplicates(
        subset=["destination_id", "month"]
    )

    numeric_columns = [

        "month",

        "average_temperature_c_est",

        "rainfall_mm_est",

        "sunshine_index_1_10_est"

    ]

    for column in numeric_columns:

        if column in df.columns:

            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

    return df


# ============================================================
# CLEAN COST DATA
# ============================================================

def clean_cost_data(df):

    df = df.copy()

    numeric_columns = [

        "budget_daily_usd",

        "midrange_daily_usd",

        "premium_daily_usd",

        "food_daily_usd_est",

        "local_transport_daily_usd_est",

        "activities_daily_usd_est",

        "misc_daily_usd_est"

    ]

    for column in numeric_columns:

        if column in df.columns:

            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

    return df


# ============================================================
# CLEAN REVIEW DATA
# ============================================================

def clean_review_data(df):

    df = df.copy()

    df = df.drop_duplicates(
        subset=["review_id"]
    )

    df["rating_1_5"] = pd.to_numeric(
        df["rating_1_5"],
        errors="coerce"
    )

    df = df.dropna(
        subset=["rating_1_5"]
    )

    return df


# ============================================================
# PREPARE ALL DATASETS
# ============================================================

def preprocess_all_data(datasets):

    processed = datasets.copy()

    processed["destinations"] = clean_destination_data(
        processed["destinations"]
    )

    processed["weather"] = clean_weather_data(
        processed["weather"]
    )

    processed["travel_costs"] = clean_cost_data(
        processed["travel_costs"]
    )

    processed["reviews"] = clean_review_data(
        processed["reviews"]
    )

    return processed