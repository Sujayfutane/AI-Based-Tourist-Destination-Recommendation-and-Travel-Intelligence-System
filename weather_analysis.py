# ============================================================
# AI-BASED TOURIST DESTINATION RECOMMENDATION
# AND TRAVEL INTELLIGENCE SYSTEM
#
# MODULE: WEATHER ANALYSIS
# ============================================================

import pandas as pd
import numpy as np


# ============================================================
# MONTH NAME MAPPING
# ============================================================

MONTH_NAMES = {

    1: "January",
    2: "February",
    3: "March",
    4: "April",
    5: "May",
    6: "June",
    7: "July",
    8: "August",
    9: "September",
    10: "October",
    11: "November",
    12: "December"

}


# ============================================================
# PREPARE WEATHER DATA
# ============================================================

def prepare_weather_data(df):

    result = df.copy()

    result["month_name"] = result["month"].map(
        MONTH_NAMES
    )

    return result


# ============================================================
# MONTHLY WEATHER ANALYSIS
# ============================================================

def get_monthly_weather(df, destination_id):

    result = df[

        df["destination_id"] == destination_id

    ].copy()

    return prepare_weather_data(result).sort_values(
        "month"
    )


# ============================================================
# TEMPERATURE ANALYSIS
# ============================================================

def analyze_temperature(df):

    return (

        df.groupby("destination_id")

        .agg(

            average_temperature=(
                "average_temperature_c_est", "mean"
            ),

            maximum_temperature=(
                "average_temperature_c_est", "max"
            ),

            minimum_temperature=(
                "average_temperature_c_est", "min"
            )

        )

        .reset_index()

    )


# ============================================================
# RAINFALL ANALYSIS
# ============================================================

def analyze_rainfall(df):

    return (

        df.groupby("destination_id")

        .agg(

            average_rainfall=(
                "rainfall_mm_est", "mean"
            ),

            maximum_rainfall=(
                "rainfall_mm_est", "max"
            ),

            total_annual_rainfall_est=(
                "rainfall_mm_est", "sum"
            )

        )

        .reset_index()

    )


# ============================================================
# WEATHER SUITABILITY SCORE
# ============================================================

def calculate_weather_suitability(

    df,

    preferred_month=None,

    preferred_temperature=25,

    maximum_rainfall=150

):

    result = df.copy()

    # Temperature suitability.
    result["temperature_score"] = np.maximum(

        0,

        100 - (

            abs(

                result["average_temperature_c_est"]

                - preferred_temperature

            ) * 5

        )

    )

    # Rainfall suitability.
    result["rainfall_score"] = np.where(

        result["rainfall_mm_est"] <= maximum_rainfall,

        100,

        np.maximum(

            0,

            100 - (

                (

                    result["rainfall_mm_est"]

                    - maximum_rainfall

                ) / max(maximum_rainfall, 1) * 50

            )

        )

    )

    # Sunshine suitability.
    result["sunshine_score"] = (

        result["sunshine_index_1_10_est"] * 10

    )

    # Combined score.
    result["weather_suitability_score"] = (

        result["temperature_score"] * 0.40

        +

        result["rainfall_score"] * 0.35

        +

        result["sunshine_score"] * 0.25

    ).round(2)

    if preferred_month is not None:

        result = result[
            result["month"] == preferred_month
        ]

    return result.sort_values(
        "weather_suitability_score",
        ascending=False
    )


# ============================================================
# BEST MONTHS FOR A DESTINATION
# ============================================================

def get_best_travel_months(

    weather_df,

    destination_id,

    preferred_temperature=25

):

    selected = get_monthly_weather(
        weather_df,
        destination_id
    )

    if selected.empty:

        return selected

    result = calculate_weather_suitability(

        selected,

        preferred_temperature=preferred_temperature

    )

    return result.head(5)


# ============================================================
# DESTINATION WEATHER COMPARISON
# ============================================================

def compare_destination_weather(

    weather_df,

    destination_ids,

    month=None

):

    result = weather_df[

        weather_df["destination_id"].isin(
            destination_ids
        )

    ].copy()

    if month is not None:

        result = result[
            result["month"] == month
        ]

    return prepare_weather_data(result)


# ============================================================
# COMPLETE WEATHER ANALYSIS
# ============================================================

def perform_weather_analysis(df):

    return {

        "temperature":
            analyze_temperature(df),

        "rainfall":
            analyze_rainfall(df),

        "weather_suitability":
            calculate_weather_suitability(df),

        "prepared_weather":
            prepare_weather_data(df)

    }