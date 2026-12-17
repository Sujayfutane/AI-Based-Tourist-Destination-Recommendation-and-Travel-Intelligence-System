# ============================================================
# AI-BASED TOURIST DESTINATION RECOMMENDATION
# AND TRAVEL INTELLIGENCE SYSTEM
#
# MODULE: COST ANALYSIS
# ============================================================

import pandas as pd
import numpy as np


# ============================================================
# MERGE DESTINATION AND COST DATA
# ============================================================

def merge_destination_costs(destinations, costs):

    result = destinations.merge(

        costs,

        on="destination_id",

        how="left"

    )

    return result


# ============================================================
# DAILY BUDGET COMPARISON
# ============================================================

def compare_daily_budgets(df):

    columns = [

        "destination_id",

        "destination_name",

        "country",

        "budget_daily_usd",

        "midrange_daily_usd",

        "premium_daily_usd"

    ]

    result = df[columns].copy()

    return result.sort_values(
        "budget_daily_usd"
    )


# ============================================================
# ESTIMATE TOTAL TRIP COST
# ============================================================

def calculate_trip_cost(

    daily_budget,

    number_of_days,

    number_of_travelers=1,

    transportation_cost=0,

    additional_expenses=0

):

    accommodation_and_daily_cost = (

        daily_budget

        * number_of_days

        * number_of_travelers

    )

    total_cost = (

        accommodation_and_daily_cost

        +

        transportation_cost

        +

        additional_expenses

    )

    return {

        "daily_budget": daily_budget,

        "number_of_days": number_of_days,

        "number_of_travelers": number_of_travelers,

        "daily_expenses": accommodation_and_daily_cost,

        "transportation_cost": transportation_cost,

        "additional_expenses": additional_expenses,

        "total_estimated_cost": round(total_cost, 2)

    }


# ============================================================
# AFFORDABILITY CLASSIFICATION
# ============================================================

def classify_travel_cost(df):

    result = df.copy()

    result["cost_category"] = pd.cut(

        result["budget_daily_usd"],

        bins=[-1, 50, 100, 200, float("inf")],

        labels=[

            "Budget Friendly",

            "Affordable",

            "Moderate",

            "Premium"

        ]

    )

    return result


# ============================================================
# ACCOMMODATION ANALYSIS
# ============================================================

def analyze_accommodation(df):

    result = (

        df.groupby("accommodation_tier")

        .agg(

            average_minimum_price=(

                "nightly_price_low_usd_est",

                "mean"

            ),

            average_maximum_price=(

                "nightly_price_high_usd_est",

                "mean"

            )

        )

        .reset_index()

    )

    return result


# ============================================================
# COST COMPONENT ANALYSIS
# ============================================================

def analyze_cost_components(df):

    columns = [

        "food_daily_usd_est",

        "local_transport_daily_usd_est",

        "activities_daily_usd_est",

        "misc_daily_usd_est"

    ]

    available = [

        column for column in columns

        if column in df.columns

    ]

    return df[available].mean().reset_index(
        name="average_daily_cost_usd"
    ).rename(
        columns={"index": "expense_category"}
    )


# ============================================================
# MOST AFFORDABLE DESTINATIONS
# ============================================================

def get_most_affordable_destinations(

    destinations,

    limit=10

):

    return destinations.sort_values(

        "average_daily_budget_usd",

        ascending=True

    ).head(limit)


# ============================================================
# COMPLETE COST ANALYSIS
# ============================================================

def perform_cost_analysis(

    destinations,

    costs,

    accommodation

):

    merged = merge_destination_costs(
        destinations,
        costs
    )

    return {

        "daily_budgets":
            compare_daily_budgets(merged),

        "affordable_destinations":
            get_most_affordable_destinations(
                destinations
            ),

        "cost_categories":
            classify_travel_cost(merged),

        "accommodation_analysis":
            analyze_accommodation(accommodation),

        "expense_analysis":
            analyze_cost_components(costs)

    }