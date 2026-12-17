# ============================================================
# AI-BASED TOURIST DESTINATION RECOMMENDATION
# AND TRAVEL INTELLIGENCE SYSTEM
#
# MODULE: RECOMMENDATION ENGINE
# ============================================================

import pandas as pd
import numpy as np


# ============================================================
# RECOMMENDATION WEIGHTS
# ============================================================

DEFAULT_WEIGHTS = {

    "popularity_index_100": 0.15,

    "average_rating_5": 0.15,

    "scenic_score_10": 0.15,

    "heritage_score_10": 0.10,

    "food_score_10": 0.10,

    "adventure_score_10": 0.10,

    "family_friendly_score_10": 0.10,

    "safety_perception_score_10": 0.05,

    "affordability_score": 0.10

}


# ============================================================
# CALCULATE AFFORDABILITY SCORE
# ============================================================

def calculate_affordability(df, maximum_budget):

    result = df.copy()

    if maximum_budget <= 0:

        result["affordability_score"] = 0

        return result

    result["affordability_score"] = np.where(

        result["average_daily_budget_usd"] <= maximum_budget,

        10,

        np.maximum(

            0,

            10 - (

                (

                    result["average_daily_budget_usd"]

                    - maximum_budget

                ) / maximum_budget * 10

            )

        )

    )

    return result


# ============================================================
# GENERATE RECOMMENDATION SCORE
# ============================================================

def calculate_recommendation_score(df, weights=None):

    result = df.copy()

    weights = weights or DEFAULT_WEIGHTS

    result["recommendation_score"] = 0.0

    for column, weight in weights.items():

        if column not in result.columns:

            continue

        if column == "average_rating_5":

            normalized = (
                result[column].clip(0, 5) / 5 * 100
            )

        elif column == "popularity_index_100":

            normalized = result[column].clip(0, 100)

        else:

            normalized = (
                result[column].clip(0, 10) * 10
            )

        result["recommendation_score"] += (
            normalized * weight
        )

    return result.sort_values(
        "recommendation_score",
        ascending=False
    )


# ============================================================
# FILTER DESTINATIONS
# ============================================================

def filter_destinations(

    df,

    country=None,

    category=None,

    maximum_budget=None,

    minimum_rating=0,

    minimum_popularity=0

):

    result = df.copy()

    if country and country != "All":

        result = result[
            result["country"] == country
        ]

    if category and category != "All":

        result = result[
            result["primary_category"] == category
        ]

    if maximum_budget is not None:

        result = result[
            result["average_daily_budget_usd"]
            <= maximum_budget
        ]

    result = result[
        result["average_rating_5"] >= minimum_rating
    ]

    result = result[
        result["popularity_index_100"] >= minimum_popularity
    ]

    return result


# ============================================================
# PERSONALIZED RECOMMENDATION
# ============================================================

def recommend_destinations(

    df,

    country="All",

    category="All",

    maximum_budget=200,

    minimum_rating=3,

    minimum_popularity=0,

    traveler_type="Solo",

    preferred_interest="Nature",

    number_of_recommendations=10

):

    result = filter_destinations(

        df,

        country=country,

        category=category,

        maximum_budget=maximum_budget,

        minimum_rating=minimum_rating,

        minimum_popularity=minimum_popularity

    )

    if result.empty:

        return pd.DataFrame()

    result = calculate_affordability(
        result,
        maximum_budget
    )

    weights = DEFAULT_WEIGHTS.copy()

    # Adjust weights according to travel preference.

    if preferred_interest == "Nature":

        weights["scenic_score_10"] = 0.25

        weights["adventure_score_10"] = 0.05

    elif preferred_interest == "Adventure":

        weights["adventure_score_10"] = 0.25

        weights["scenic_score_10"] = 0.10

    elif preferred_interest == "Heritage":

        weights["heritage_score_10"] = 0.25

        weights["scenic_score_10"] = 0.10

    elif preferred_interest == "Food":

        weights["food_score_10"] = 0.25

        weights["scenic_score_10"] = 0.10

    elif preferred_interest == "Family":

        weights["family_friendly_score_10"] = 0.25

        weights["scenic_score_10"] = 0.10

    # Normalize weights to maintain a 100% total.

    total_weight = sum(weights.values())

    weights = {

        key: value / total_weight

        for key, value in weights.items()

    }

    result = calculate_recommendation_score(
        result,
        weights
    )

    result["traveler_type"] = traveler_type

    result["recommended_interest"] = preferred_interest

    result["recommendation_reason"] = (

        "Recommended based on destination characteristics, "

        "selected interests, rating, popularity and budget."

    )

    return result.head(
        number_of_recommendations
    ).reset_index(drop=True)


# ============================================================
# GENERATE RECOMMENDATION EXPLANATION
# ============================================================

def generate_recommendation_explanation(row):

    reasons = []

    if row["average_rating_5"] >= 4.5:

        reasons.append("Highly rated destination")

    if row["popularity_index_100"] >= 85:

        reasons.append("Very popular destination")

    if row["scenic_score_10"] >= 8:

        reasons.append("Excellent scenic attractions")

    if row["heritage_score_10"] >= 8:

        reasons.append("Rich historical heritage")

    if row["food_score_10"] >= 8:

        reasons.append("Strong food experience score")

    if row["adventure_score_10"] >= 8:

        reasons.append("Good adventure opportunities")

    if row["family_friendly_score_10"] >= 8:

        reasons.append("Family-friendly characteristics")

    if not reasons:

        reasons.append("Matches the selected recommendation criteria")

    return ", ".join(reasons)