# ============================================================
# AI-BASED TOURIST DESTINATION RECOMMENDATION
# AND TRAVEL INTELLIGENCE SYSTEM
#
# MODULE: POPULARITY ANALYSIS
# ============================================================

import pandas as pd
import numpy as np


# ============================================================
# TOP POPULAR DESTINATIONS
# ============================================================

def get_top_popular_destinations(df, limit=10):

    return df.sort_values(
        by="popularity_index_100",
        ascending=False
    ).head(limit).reset_index(drop=True)


# ============================================================
# LEAST POPULAR DESTINATIONS
# ============================================================

def get_least_popular_destinations(df, limit=10):

    return df.sort_values(
        by="popularity_index_100",
        ascending=True
    ).head(limit).reset_index(drop=True)


# ============================================================
# COUNTRY-WISE POPULARITY
# ============================================================

def country_popularity_analysis(df):

    result = (

        df.groupby("country")

        .agg(

            average_popularity=(
                "popularity_index_100", "mean"
            ),

            total_destinations=(
                "destination_id", "count"
            ),

            average_rating=(
                "average_rating_5", "mean"
            )

        )

        .reset_index()

    )

    return result.sort_values(
        "average_popularity",
        ascending=False
    )


# ============================================================
# CATEGORY-WISE POPULARITY
# ============================================================

def category_popularity_analysis(df):

    result = (

        df.groupby("primary_category")

        .agg(

            average_popularity=(
                "popularity_index_100", "mean"
            ),

            destination_count=(
                "destination_id", "count"
            )

        )

        .reset_index()

    )

    return result.sort_values(
        "average_popularity",
        ascending=False
    )


# ============================================================
# POPULARITY AND RATING RELATIONSHIP
# ============================================================

def popularity_rating_relationship(df):

    return df[

        [

            "destination_name",

            "country",

            "popularity_index_100",

            "average_rating_5"

        ]

    ].copy()


# ============================================================
# POPULARITY CLASSIFICATION
# ============================================================

def classify_popularity(df):

    result = df.copy()

    result["popularity_category"] = pd.cut(

        result["popularity_index_100"],

        bins=[-1, 40, 60, 80, 100],

        labels=[

            "Low Popularity",

            "Moderate Popularity",

            "High Popularity",

            "Very High Popularity"

        ]

    )

    return result


# ============================================================
# COMPLETE POPULARITY ANALYSIS
# ============================================================

def perform_popularity_analysis(df):

    return {

        "top_destinations":
            get_top_popular_destinations(df),

        "least_popular":
            get_least_popular_destinations(df),

        "country_analysis":
            country_popularity_analysis(df),

        "category_analysis":
            category_popularity_analysis(df),

        "rating_relationship":
            popularity_rating_relationship(df),

        "classification":
            classify_popularity(df)

    }