# ============================================================
# AI-BASED TOURIST DESTINATION RECOMMENDATION
# AND TRAVEL INTELLIGENCE SYSTEM
#
# MODEL 2: DESTINATION RANKING MODEL
#
# Method:
# Multi-Criteria Decision Analysis
# Weighted Destination Ranking
# ============================================================

import pandas as pd
import numpy as np


# ============================================================
# 1. DEFAULT RANKING WEIGHTS
# ============================================================

DEFAULT_RANKING_WEIGHTS = {

    "average_rating_5": 0.15,

    "popularity_index_100": 0.15,

    "scenic_score_10": 0.15,

    "heritage_score_10": 0.10,

    "food_score_10": 0.10,

    "adventure_score_10": 0.10,

    "family_friendly_score_10": 0.10,

    "safety_perception_score_10": 0.10,

    "affordability_score": 0.05

}


# ============================================================
# 2. NORMALIZE DESTINATION SCORES
# ============================================================

def normalize_destination_scores(df):

    if df is None or df.empty:

        return pd.DataFrame()

    data = df.copy()

    if "average_daily_budget_usd" in data.columns:

        budgets = pd.to_numeric(
            data["average_daily_budget_usd"],
            errors="coerce"
        )

        max_budget = budgets.max()

        if pd.notna(max_budget) and max_budget > 0:

            data["affordability_score"] = (
                1 - budgets / max_budget
            ) * 10

        else:

            data["affordability_score"] = 5

    else:

        data["affordability_score"] = 5

    return data


# ============================================================
# 3. CALCULATE RANKING SCORE
# ============================================================

def calculate_ranking_score(
    df,
    weights=None
):

    if df is None or df.empty:

        return pd.DataFrame()

    data = normalize_destination_scores(df)

    weights = weights or DEFAULT_RANKING_WEIGHTS

    available_weights = {
        feature: weight
        for feature, weight in weights.items()
        if feature in data.columns
    }

    if not available_weights:

        raise ValueError(
            "No valid ranking features are available."
        )

    weight_total = sum(
        available_weights.values()
    )

    if weight_total <= 0:

        raise ValueError(
            "Ranking weights must have a positive total."
        )

    # Normalize weights.

    available_weights = {
        feature: weight / weight_total
        for feature, weight in available_weights.items()
    }

    final_scores = []

    for _, row in data.iterrows():

        weighted_score = 0

        for feature, weight in available_weights.items():

            value = pd.to_numeric(
                row[feature],
                errors="coerce"
            )

            if pd.isna(value):
                value = 0

            if feature == "average_rating_5":

                normalized_value = (
                    value / 5
                ) * 100

            elif feature == "popularity_index_100":

                normalized_value = value

            else:

                normalized_value = (
                    value / 10
                ) * 100

            weighted_score += (
                normalized_value * weight
            )

        final_scores.append(
            round(weighted_score, 2)
        )

    data["ranking_score"] = final_scores

    data = data.sort_values(
        by="ranking_score",
        ascending=False
    ).reset_index(drop=True)

    data["destination_rank"] = (
        data.index + 1
    )

    return data


# ============================================================
# 4. RANK DESTINATIONS BY SPECIFIC FACTOR
# ============================================================

def rank_by_factor(
    df,
    factor,
    ascending=False,
    limit=10
):

    if df is None or df.empty:

        return pd.DataFrame()

    if factor not in df.columns:

        raise ValueError(
            f"Ranking factor '{factor}' not found."
        )

    result = df.copy()

    result[factor] = pd.to_numeric(
        result[factor],
        errors="coerce"
    )

    result = result.dropna(
        subset=[factor]
    )

    return result.sort_values(
        by=factor,
        ascending=ascending
    ).head(limit).reset_index(drop=True)


# ============================================================
# 5. RANK MOST AFFORDABLE DESTINATIONS
# ============================================================

def rank_by_affordability(
    df,
    limit=10
):

    return rank_by_factor(
        df,
        factor="average_daily_budget_usd",
        ascending=True,
        limit=limit
    )


# ============================================================
# 6. RANK MOST POPULAR DESTINATIONS
# ============================================================

def rank_by_popularity(
    df,
    limit=10
):

    return rank_by_factor(
        df,
        factor="popularity_index_100",
        ascending=False,
        limit=limit
    )


# ============================================================
# 7. RANK HIGHEST RATED DESTINATIONS
# ============================================================

def rank_by_rating(
    df,
    limit=10
):

    return rank_by_factor(
        df,
        factor="average_rating_5",
        ascending=False,
        limit=limit
    )


# ============================================================
# 8. GENERATE DESTINATION RANKING REPORT
# ============================================================

def generate_ranking_report(df):

    if df is None or df.empty:

        return {}

    overall_ranking = calculate_ranking_score(df)

    report = {

        "overall_ranking": overall_ranking,

        "top_rated": rank_by_rating(
            df,
            limit=10
        ),

        "most_popular": rank_by_popularity(
            df,
            limit=10
        ),

        "most_affordable": rank_by_affordability(
            df,
            limit=10
        )

    }

    return report


# ============================================================
# 9. CUSTOM WEIGHT RANKING
# ============================================================

def custom_destination_ranking(
    df,
    popularity_weight=0.20,
    rating_weight=0.20,
    scenic_weight=0.15,
    heritage_weight=0.10,
    food_weight=0.10,
    adventure_weight=0.10,
    family_weight=0.05,
    safety_weight=0.05,
    affordability_weight=0.05
):

    custom_weights = {

        "popularity_index_100": popularity_weight,

        "average_rating_5": rating_weight,

        "scenic_score_10": scenic_weight,

        "heritage_score_10": heritage_weight,

        "food_score_10": food_weight,

        "adventure_score_10": adventure_weight,

        "family_friendly_score_10": family_weight,

        "safety_perception_score_10": safety_weight,

        "affordability_score": affordability_weight

    }

    return calculate_ranking_score(
        df,
        weights=custom_weights
    )


# ============================================================
# END OF RANKING MODEL
# ============================================================