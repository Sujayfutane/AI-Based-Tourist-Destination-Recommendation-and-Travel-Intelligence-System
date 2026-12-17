# ============================================================
# AI-BASED TOURIST DESTINATION RECOMMENDATION
# AND TRAVEL INTELLIGENCE SYSTEM
#
# MODULE: DESTINATION COMPARISON
# ============================================================

import pandas as pd
import numpy as np


# ============================================================
# COMPARE SELECTED DESTINATIONS
# ============================================================

def compare_destinations(df, destination_names):

    selected = df[
        df["destination_name"].isin(destination_names)
    ].copy()

    if selected.empty:

        return pd.DataFrame()

    columns = [

        "destination_name",

        "country",

        "primary_category",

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

    return selected[columns].reset_index(drop=True)


# ============================================================
# CALCULATE COMPARISON SCORE
# ============================================================

def calculate_comparison_score(df):

    result = df.copy()

    result["comparison_score"] = (

        (result["average_rating_5"] / 5) * 20

        +

        result["popularity_index_100"] * 0.20

        +

        result["scenic_score_10"] * 0.10

        +

        result["heritage_score_10"] * 0.10

        +

        result["food_score_10"] * 0.10

        +

        result["adventure_score_10"] * 0.10

        +

        result["family_friendly_score_10"] * 0.10

        +

        result["safety_perception_score_10"] * 0.10

    )

    return result.sort_values(
        "comparison_score",
        ascending=False
    )


# ============================================================
# IDENTIFY BEST DESTINATION BY FACTOR
# ============================================================

def identify_best_destination(df):

    factors = [

        "average_rating_5",

        "popularity_index_100",

        "scenic_score_10",

        "heritage_score_10",

        "food_score_10",

        "adventure_score_10",

        "family_friendly_score_10",

        "safety_perception_score_10"

    ]

    results = {}

    for factor in factors:

        index = df[factor].idxmax()

        results[factor] = {

            "destination": df.loc[
                index, "destination_name"
            ],

            "score": df.loc[
                index, factor
            ]

        }

    return results


# ============================================================
# COST DIFFERENCE ANALYSIS
# ============================================================

def compare_travel_costs(df):

    result = df.copy()

    result["cost_rank"] = result[
        "average_daily_budget_usd"
    ].rank(method="min")

    result["cost_category"] = pd.cut(

        result["average_daily_budget_usd"],

        bins=[-1, 50, 100, 200, float("inf")],

        labels=[
            "Very Affordable",
            "Affordable",
            "Moderate",
            "Expensive"
        ]

    )

    return result.sort_values(
        "average_daily_budget_usd"
    )


# ============================================================
# COMPARISON SUMMARY
# ============================================================

def generate_comparison_summary(df):

    if df.empty:

        return {}

    return {

        "selected_destinations": len(df),

        "highest_rated": df.loc[
            df["average_rating_5"].idxmax(),
            "destination_name"
        ],

        "most_popular": df.loc[
            df["popularity_index_100"].idxmax(),
            "destination_name"
        ],

        "most_affordable": df.loc[
            df["average_daily_budget_usd"].idxmin(),
            "destination_name"
        ],

        "most_expensive": df.loc[
            df["average_daily_budget_usd"].idxmax(),
            "destination_name"
        ]

    }