# ============================================================
# AI-BASED TOURIST DESTINATION RECOMMENDATION
# AND TRAVEL INTELLIGENCE SYSTEM
#
# MODULE: ATTRACTION ANALYSIS
# ============================================================

import pandas as pd
import numpy as np


# ============================================================
# DESTINATION ATTRACTIONS
# ============================================================

def get_destination_attractions(

    attractions,

    destination_id

):

    return attractions[

        attractions["destination_id"] == destination_id

    ].copy()


# ============================================================
# ATTRACTION COUNT
# ============================================================

def calculate_attraction_count(attractions):

    result = (

        attractions.groupby("destination_id")

        .agg(

            total_attractions=(

                "attraction_id",

                "count"

            )

        )

        .reset_index()

    )

    return result.sort_values(
        "total_attractions",
        ascending=False
    )


# ============================================================
# CATEGORY DISTRIBUTION
# ============================================================

def attraction_category_analysis(attractions):

    result = (

        attractions.groupby("attraction_category")

        .agg(

            attraction_count=(

                "attraction_id",

                "count"

            ),

            average_visit_hours=(

                "estimated_visit_hours",

                "mean"

            )

        )

        .reset_index()

    )

    return result.sort_values(
        "attraction_count",
        ascending=False
    )


# ============================================================
# ATTRACTION PRIORITY ANALYSIS
# ============================================================

def get_high_priority_attractions(

    attractions,

    limit=10

):

    return attractions.sort_values(

        "suggested_visit_priority_1_5",

        ascending=False

    ).head(limit)


# ============================================================
# ATTRACTION DIVERSITY SCORE
# ============================================================

def calculate_attraction_diversity(attractions):

    result = (

        attractions.groupby("destination_id")

        .agg(

            total_attractions=(

                "attraction_id",

                "count"

            ),

            unique_categories=(

                "attraction_category",

                "nunique"

            ),

            average_priority=(

                "suggested_visit_priority_1_5",

                "mean"

            )

        )

        .reset_index()

    )

    result["diversity_score"] = (

        result["unique_categories"] * 50

        +

        result["average_priority"] * 10

    )

    return result.sort_values(
        "diversity_score",
        ascending=False
    )


# ============================================================
# MERGE ATTRACTIONS WITH DESTINATIONS
# ============================================================

def merge_attraction_destinations(

    destinations,

    attractions

):

    return attractions.merge(

        destinations[

            [

                "destination_id",

                "destination_name",

                "country"

            ]

        ],

        on="destination_id",

        how="left"

    )


# ============================================================
# COMPLETE ATTRACTION ANALYSIS
# ============================================================

def perform_attraction_analysis(

    attractions,

    destinations

):

    merged = merge_attraction_destinations(

        destinations,

        attractions

    )

    return {

        "attraction_count":
            calculate_attraction_count(attractions),

        "category_analysis":
            attraction_category_analysis(attractions),

        "high_priority":
            get_high_priority_attractions(attractions),

        "diversity":
            calculate_attraction_diversity(attractions),

        "all_attractions":
            merged

    }