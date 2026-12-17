# ============================================================
# AI-BASED TOURIST DESTINATION RECOMMENDATION
# AND TRAVEL INTELLIGENCE SYSTEM
#
# MODULE: DESTINATION ANALYSIS
# ============================================================

import pandas as pd
import numpy as np


# ============================================================
# DESTINATION SUMMARY
# ============================================================

def get_destination_summary(df):

    if df.empty:
        return {}

    return {

        "total_destinations": len(df),

        "total_countries": df["country"].nunique(),

        "total_categories": df["primary_category"].nunique(),

        "average_rating": round(
            df["average_rating_5"].mean(), 2
        ),

        "average_popularity": round(
            df["popularity_index_100"].mean(), 2
        ),

        "average_daily_budget": round(
            df["average_daily_budget_usd"].mean(), 2
        )

    }


# ============================================================
# TOP RATED DESTINATIONS
# ============================================================

def get_top_rated_destinations(df, limit=10):

    return df.sort_values(
        by="average_rating_5",
        ascending=False
    ).head(limit)


# ============================================================
# MOST POPULAR DESTINATIONS
# ============================================================

def get_most_popular_destinations(df, limit=10):

    return df.sort_values(
        by="popularity_index_100",
        ascending=False
    ).head(limit)


# ============================================================
# COUNTRY-WISE DESTINATION ANALYSIS
# ============================================================

def analyze_country_distribution(df):

    result = (

        df.groupby("country")

        .agg(

            total_destinations=(
                "destination_id", "count"
            ),

            average_rating=(
                "average_rating_5", "mean"
            ),

            average_popularity=(
                "popularity_index_100", "mean"
            ),

            average_budget=(
                "average_daily_budget_usd", "mean"
            )

        )

        .reset_index()

    )

    return result.sort_values(
        "total_destinations",
        ascending=False
    )


# ============================================================
# CATEGORY-WISE ANALYSIS
# ============================================================

def analyze_category_distribution(df):

    result = (

        df.groupby("primary_category")

        .agg(

            destination_count=(
                "destination_id", "count"
            ),

            average_rating=(
                "average_rating_5", "mean"
            ),

            average_popularity=(
                "popularity_index_100", "mean"
            )

        )

        .reset_index()

    )

    return result.sort_values(
        "destination_count",
        ascending=False
    )


# ============================================================
# DESTINATION PERFORMANCE SCORE
# ============================================================

def calculate_destination_performance(df):

    result = df.copy()

    result["performance_score"] = (

        result["average_rating_5"] / 5 * 20

        +

        result["popularity_index_100"] * 0.20

        +

        result["scenic_score_10"] * 2

        +

        result["heritage_score_10"] * 2

        +

        result["food_score_10"] * 2

        +

        result["safety_perception_score_10"] * 2

    )

    return result.sort_values(
        "performance_score",
        ascending=False
    )


# ============================================================
# AFFORDABILITY ANALYSIS
# ============================================================

def analyze_affordability(df):

    result = df.copy()

    result["affordability_category"] = pd.cut(

        result["average_daily_budget_usd"],

        bins=[-1, 50, 100, 200, float("inf")],

        labels=[
            "Very Affordable",
            "Affordable",
            "Moderate",
            "Expensive"
        ]

    )

    return result


# ============================================================
# COMPLETE DESTINATION ANALYSIS
# ============================================================

def perform_destination_analysis(df):

    return {

        "summary": get_destination_summary(df),

        "top_rated": get_top_rated_destinations(df),

        "most_popular": get_most_popular_destinations(df),

        "country_analysis": analyze_country_distribution(df),

        "category_analysis": analyze_category_distribution(df),

        "performance": calculate_destination_performance(df),

        "affordability": analyze_affordability(df)

    }