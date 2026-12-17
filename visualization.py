# ============================================================
# AI-BASED TOURIST DESTINATION RECOMMENDATION
# AND TRAVEL INTELLIGENCE SYSTEM
#
# MODULE: VISUALIZATION
# PURPOSE:
# Interactive charts and visual analytics using Plotly
# ============================================================

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


# ============================================================
# 1. COMMON CHART CONFIGURATION
# ============================================================

CHART_TEMPLATE = "plotly_white"


def apply_chart_layout(fig, title=None, height=450):

    fig.update_layout(
        title=title,
        template=CHART_TEMPLATE,
        height=height,
        margin=dict(
            l=40,
            r=40,
            t=70,
            b=40
        ),
        font=dict(
            family="Arial",
            size=12
        ),
        legend_title_text="Category"
    )

    return fig


# ============================================================
# 2. POPULARITY BAR CHART
# ============================================================

def create_popularity_chart(df, limit=10):

    if df is None or df.empty:
        return go.Figure()

    required_columns = [
        "destination_name",
        "popularity_index_100"
    ]

    if not all(col in df.columns for col in required_columns):
        return go.Figure()

    chart_data = (
        df.sort_values(
            by="popularity_index_100",
            ascending=False
        )
        .head(limit)
    )

    fig = px.bar(
        chart_data,
        x="destination_name",
        y="popularity_index_100",
        color="popularity_index_100",
        color_continuous_scale="Viridis",
        text_auto=".1f",
        title="Top Tourist Destinations by Popularity",
        labels={
            "destination_name": "Destination",
            "popularity_index_100": "Popularity Index"
        }
    )

    fig.update_layout(
        xaxis_tickangle=-35
    )

    return apply_chart_layout(fig)


# ============================================================
# 3. DESTINATION RATING CHART
# ============================================================

def create_rating_chart(df, limit=10):

    if df is None or df.empty:
        return go.Figure()

    required_columns = [
        "destination_name",
        "average_rating_5"
    ]

    if not all(col in df.columns for col in required_columns):
        return go.Figure()

    chart_data = (
        df.sort_values(
            by="average_rating_5",
            ascending=False
        )
        .head(limit)
    )

    fig = px.bar(
        chart_data,
        x="destination_name",
        y="average_rating_5",
        color="average_rating_5",
        color_continuous_scale="Blues",
        text_auto=".2f",
        title="Highest Rated Tourist Destinations",
        labels={
            "destination_name": "Destination",
            "average_rating_5": "Average Rating"
        }
    )

    fig.update_layout(
        xaxis_tickangle=-35,
        yaxis=dict(range=[0, 5])
    )

    return apply_chart_layout(fig)


# ============================================================
# 4. RATING VS POPULARITY SCATTER PLOT
# ============================================================

def create_rating_popularity_scatter(df):

    if df is None or df.empty:
        return go.Figure()

    required_columns = [
        "destination_name",
        "average_rating_5",
        "popularity_index_100",
        "country"
    ]

    if not all(col in df.columns for col in required_columns):
        return go.Figure()

    fig = px.scatter(
        df,
        x="average_rating_5",
        y="popularity_index_100",
        color="country",
        size="popularity_index_100",
        hover_name="destination_name",
        title="Relationship Between Destination Rating and Popularity",
        labels={
            "average_rating_5": "Average Rating (out of 5)",
            "popularity_index_100": "Popularity Index"
        }
    )

    fig.update_layout(
        xaxis=dict(range=[0, 5.2]),
        yaxis=dict(range=[0, 105])
    )

    return apply_chart_layout(fig)


# ============================================================
# 5. COUNTRY DISTRIBUTION CHART
# ============================================================

def create_country_chart(df):

    if df is None or df.empty or "country" not in df.columns:
        return go.Figure()

    country_data = (
        df.groupby("country")
        .size()
        .reset_index(name="destination_count")
        .sort_values(
            by="destination_count",
            ascending=False
        )
    )

    fig = px.bar(
        country_data,
        x="country",
        y="destination_count",
        color="destination_count",
        color_continuous_scale="Teal",
        text="destination_count",
        title="Tourist Destinations by Country",
        labels={
            "country": "Country",
            "destination_count": "Number of Destinations"
        }
    )

    fig.update_layout(
        xaxis_tickangle=-35
    )

    return apply_chart_layout(fig)


# ============================================================
# 6. DESTINATION CATEGORY CHART
# ============================================================

def create_category_chart(df):

    if df is None or df.empty:
        return go.Figure()

    if "primary_category" not in df.columns:
        return go.Figure()

    category_data = (
        df.groupby("primary_category")
        .size()
        .reset_index(name="destination_count")
        .sort_values(
            by="destination_count",
            ascending=False
        )
    )

    fig = px.pie(
        category_data,
        names="primary_category",
        values="destination_count",
        hole=0.45,
        title="Distribution of Tourist Destination Categories"
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent+label"
    )

    return apply_chart_layout(fig)


# ============================================================
# 7. DESTINATION COMPARISON CHART
# ============================================================

def create_comparison_chart(df):

    if df is None or df.empty:
        return go.Figure()

    score_columns = [
        "average_rating_5",
        "popularity_index_100",
        "scenic_score_10",
        "heritage_score_10",
        "food_score_10",
        "adventure_score_10",
        "family_friendly_score_10",
        "safety_perception_score_10"
    ]

    available_columns = [
        col for col in score_columns
        if col in df.columns
    ]

    if "destination_name" not in df.columns:
        return go.Figure()

    if not available_columns:
        return go.Figure()

    comparison_data = df[
        ["destination_name"] + available_columns
    ].copy()

    # Normalize scores to a 0-100 scale for visual comparison.

    for column in available_columns:

        if column == "average_rating_5":
            comparison_data[column] = (
                comparison_data[column] / 5
            ) * 100

        elif column.endswith("_score_10"):
            comparison_data[column] = (
                comparison_data[column] / 10
            ) * 100

    comparison_data = comparison_data.melt(
        id_vars="destination_name",
        var_name="Comparison Factor",
        value_name="Normalized Score"
    )

    fig = px.bar(
        comparison_data,
        x="destination_name",
        y="Normalized Score",
        color="Comparison Factor",
        barmode="group",
        title="Multi-Factor Destination Comparison",
        labels={
            "destination_name": "Destination",
            "Normalized Score": "Score (0-100)"
        }
    )

    fig.update_layout(
        xaxis_tickangle=-30,
        yaxis=dict(range=[0, 105])
    )

    return apply_chart_layout(fig, height=550)


# ============================================================
# 8. TRAVEL COST COMPARISON CHART
# ============================================================

def create_cost_comparison_chart(df):

    if df is None or df.empty:
        return go.Figure()

    required_columns = [
        "destination_name",
        "budget_daily_usd",
        "midrange_daily_usd",
        "premium_daily_usd"
    ]

    if not all(col in df.columns for col in required_columns):
        return go.Figure()

    chart_data = df[
        required_columns
    ].copy()

    chart_data = chart_data.sort_values(
        by="budget_daily_usd",
        ascending=True
    )

    chart_data = chart_data.head(15)

    chart_data = chart_data.melt(
        id_vars="destination_name",
        var_name="Travel Budget",
        value_name="Daily Cost (USD)"
    )

    fig = px.bar(
        chart_data,
        x="destination_name",
        y="Daily Cost (USD)",
        color="Travel Budget",
        barmode="group",
        title="Daily Travel Cost Comparison",
        labels={
            "destination_name": "Destination"
        }
    )

    fig.update_layout(
        xaxis_tickangle=-35
    )

    return apply_chart_layout(fig, height=550)


# ============================================================
# 9. COST COMPONENT CHART
# ============================================================

def create_cost_component_chart(df):

    if df is None or df.empty:
        return go.Figure()

    cost_columns = [
        "food_daily_usd_est",
        "local_transport_daily_usd_est",
        "activities_daily_usd_est",
        "misc_daily_usd_est"
    ]

    available_columns = [
        col for col in cost_columns
        if col in df.columns
    ]

    if not available_columns:
        return go.Figure()

    component_data = (
        df[available_columns]
        .mean()
        .reset_index()
    )

    component_data.columns = [
        "Expense Category",
        "Average Daily Cost"
    ]

    component_data["Expense Category"] = (
        component_data["Expense Category"]
        .str.replace("_daily_usd_est", "", regex=False)
        .str.replace("_", " ", regex=False)
        .str.title()
    )

    fig = px.pie(
        component_data,
        names="Expense Category",
        values="Average Daily Cost",
        hole=0.4,
        title="Average Daily Travel Expense Distribution"
    )

    return apply_chart_layout(fig)


# ============================================================
# 10. WEATHER TEMPERATURE CHART
# ============================================================

def create_temperature_chart(df):

    if df is None or df.empty:
        return go.Figure()

    required_columns = [
        "month",
        "average_temperature_c_est"
    ]

    if not all(col in df.columns for col in required_columns):
        return go.Figure()

    chart_data = df.copy()

    if "month_name" not in chart_data.columns:

        month_names = {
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

        chart_data["month_name"] = (
            pd.to_numeric(
                chart_data["month"],
                errors="coerce"
            )
            .map(month_names)
        )

    chart_data = chart_data.sort_values("month")

    fig = px.line(
        chart_data,
        x="month_name",
        y="average_temperature_c_est",
        markers=True,
        color=(
            "destination_name"
            if "destination_name" in chart_data.columns
            else None
        ),
        title="Monthly Average Temperature",
        labels={
            "month_name": "Month",
            "average_temperature_c_est": "Temperature (°C)",
            "destination_name": "Destination"
        }
    )

    return apply_chart_layout(fig)


# ============================================================
# 11. MONTHLY RAINFALL CHART
# ============================================================

def create_rainfall_chart(df):

    if df is None or df.empty:
        return go.Figure()

    required_columns = [
        "month",
        "rainfall_mm_est"
    ]

    if not all(col in df.columns for col in required_columns):
        return go.Figure()

    chart_data = df.copy()

    month_names = {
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

    chart_data["month_name"] = (
        pd.to_numeric(
            chart_data["month"],
            errors="coerce"
        )
        .map(month_names)
    )

    chart_data = chart_data.sort_values("month")

    fig = px.bar(
        chart_data,
        x="month_name",
        y="rainfall_mm_est",
        color=(
            "destination_name"
            if "destination_name" in chart_data.columns
            else None
        ),
        barmode="group",
        title="Monthly Estimated Rainfall",
        labels={
            "month_name": "Month",
            "rainfall_mm_est": "Rainfall (mm)",
            "destination_name": "Destination"
        }
    )

    return apply_chart_layout(fig)


# ============================================================
# 12. WEATHER SUITABILITY CHART
# ============================================================

def create_weather_suitability_chart(df):

    if df is None or df.empty:
        return go.Figure()

    required_columns = [
        "weather_suitability_score"
    ]

    if not all(col in df.columns for col in required_columns):
        return go.Figure()

    name_column = (
        "destination_name"
        if "destination_name" in df.columns
        else "destination_id"
    )

    if name_column not in df.columns:
        return go.Figure()

    chart_data = (
        df.sort_values(
            by="weather_suitability_score",
            ascending=False
        )
        .head(15)
    )

    fig = px.bar(
        chart_data,
        x=name_column,
        y="weather_suitability_score",
        color="weather_suitability_score",
        color_continuous_scale="RdYlGn",
        text_auto=".1f",
        title="Weather Suitability by Destination",
        labels={
            name_column: "Destination",
            "weather_suitability_score": "Weather Suitability Score"
        }
    )

    fig.update_layout(
        xaxis_tickangle=-35,
        yaxis=dict(range=[0, 100])
    )

    return apply_chart_layout(fig)


# ============================================================
# 13. ATTRACTION CATEGORY CHART
# ============================================================

def create_attraction_category_chart(df):

    if df is None or df.empty:
        return go.Figure()

    if "attraction_category" not in df.columns:
        return go.Figure()

    category_data = (
        df.groupby("attraction_category")
        .size()
        .reset_index(name="attraction_count")
        .sort_values(
            by="attraction_count",
            ascending=False
        )
    )

    fig = px.bar(
        category_data,
        x="attraction_category",
        y="attraction_count",
        color="attraction_count",
        color_continuous_scale="Plasma",
        text="attraction_count",
        title="Attractions by Category",
        labels={
            "attraction_category": "Attraction Category",
            "attraction_count": "Number of Attractions"
        }
    )

    fig.update_layout(
        xaxis_tickangle=-30
    )

    return apply_chart_layout(fig)


# ============================================================
# 14. HIGH-PRIORITY ATTRACTIONS CHART
# ============================================================

def create_attraction_priority_chart(df, limit=15):

    if df is None or df.empty:
        return go.Figure()

    required_columns = [
        "attraction_name",
        "suggested_visit_priority_1_5"
    ]

    if not all(col in df.columns for col in required_columns):
        return go.Figure()

    chart_data = (
        df.sort_values(
            by="suggested_visit_priority_1_5",
            ascending=False
        )
        .head(limit)
    )

    fig = px.bar(
        chart_data,
        x="attraction_name",
        y="suggested_visit_priority_1_5",
        color="suggested_visit_priority_1_5",
        color_continuous_scale="Viridis",
        text="suggested_visit_priority_1_5",
        title="Highest-Priority Tourist Attractions",
        labels={
            "attraction_name": "Attraction",
            "suggested_visit_priority_1_5": "Visit Priority (1-5)"
        }
    )

    fig.update_layout(
        xaxis_tickangle=-40,
        yaxis=dict(range=[0, 5.5])
    )

    return apply_chart_layout(fig, height=500)


# ============================================================
# 15. REVIEW SENTIMENT DISTRIBUTION CHART
# ============================================================

def create_sentiment_chart(df):

    if df is None or df.empty:
        return go.Figure()

    if "sentiment_label" not in df.columns:
        return go.Figure()

    sentiment_data = (
        df.groupby("sentiment_label")
        .size()
        .reset_index(name="review_count")
    )

    fig = px.pie(
        sentiment_data,
        names="sentiment_label",
        values="review_count",
        hole=0.45,
        title="Sample Review Sentiment Distribution"
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent+label"
    )

    return apply_chart_layout(fig)


# ============================================================
# 16. TRAVELER TYPE CHART
# ============================================================

def create_traveler_type_chart(df):

    if df is None or df.empty:
        return go.Figure()

    if "traveler_type" not in df.columns:
        return go.Figure()

    traveler_data = (
        df.groupby("traveler_type")
        .size()
        .reset_index(name="review_count")
        .sort_values(
            by="review_count",
            ascending=False
        )
    )

    fig = px.bar(
        traveler_data,
        x="traveler_type",
        y="review_count",
        color="traveler_type",
        text="review_count",
        title="Sample Review Records by Traveler Type",
        labels={
            "traveler_type": "Traveler Type",
            "review_count": "Number of Records"
        }
    )

    return apply_chart_layout(fig)


# ============================================================
# 17. DESTINATION PERFORMANCE CHART
# ============================================================

def create_performance_chart(df, limit=15):

    if df is None or df.empty:
        return go.Figure()

    if "destination_name" not in df.columns:
        return go.Figure()

    if "performance_score" not in df.columns:
        return go.Figure()

    chart_data = (
        df.sort_values(
            by="performance_score",
            ascending=False
        )
        .head(limit)
    )

    fig = px.bar(
        chart_data,
        x="destination_name",
        y="performance_score",
        color="performance_score",
        color_continuous_scale="Viridis",
        text_auto=".1f",
        title="Destination Overall Performance",
        labels={
            "destination_name": "Destination",
            "performance_score": "Performance Score"
        }
    )

    fig.update_layout(
        xaxis_tickangle=-35
    )

    return apply_chart_layout(fig)


# ============================================================
# 18. RECOMMENDATION SCORE CHART
# ============================================================

def create_recommendation_chart(df):

    if df is None or df.empty:
        return go.Figure()

    required_columns = [
        "destination_name",
        "recommendation_score"
    ]

    if not all(col in df.columns for col in required_columns):
        return go.Figure()

    chart_data = (
        df.sort_values(
            by="recommendation_score",
            ascending=False
        )
        .head(10)
    )

    fig = px.bar(
        chart_data,
        x="destination_name",
        y="recommendation_score",
        color="recommendation_score",
        color_continuous_scale="Viridis",
        text_auto=".2f",
        title="Personalized Destination Recommendation Ranking",
        labels={
            "destination_name": "Destination",
            "recommendation_score": "Recommendation Score"
        }
    )

    fig.update_layout(
        xaxis_tickangle=-35
    )

    return apply_chart_layout(fig)


# ============================================================
# 19. ACCOMMODATION PRICE CHART
# ============================================================

def create_accommodation_chart(df):

    if df is None or df.empty:
        return go.Figure()

    required_columns = [
        "accommodation_tier",
        "nightly_price_low_usd_est",
        "nightly_price_high_usd_est"
    ]

    if not all(col in df.columns for col in required_columns):
        return go.Figure()

    chart_data = (
        df.groupby("accommodation_tier")
        .agg(
            average_low_price=(
                "nightly_price_low_usd_est",
                "mean"
            ),
            average_high_price=(
                "nightly_price_high_usd_est",
                "mean"
            )
        )
        .reset_index()
    )

    chart_data = chart_data.melt(
        id_vars="accommodation_tier",
        var_name="Price Type",
        value_name="Nightly Price (USD)"
    )

    fig = px.bar(
        chart_data,
        x="accommodation_tier",
        y="Nightly Price (USD)",
        color="Price Type",
        barmode="group",
        title="Estimated Accommodation Price Comparison",
        labels={
            "accommodation_tier": "Accommodation Tier"
        }
    )

    return apply_chart_layout(fig)


# ============================================================
# 20. GENERIC DATAFRAME BAR CHART
# ============================================================

def create_generic_bar_chart(
    df,
    x_column,
    y_column,
    title="Data Analysis"
):

    if df is None or df.empty:
        return go.Figure()

    if x_column not in df.columns:
        return go.Figure()

    if y_column not in df.columns:
        return go.Figure()

    fig = px.bar(
        df,
        x=x_column,
        y=y_column,
        title=title,
        text_auto=".2f"
    )

    return apply_chart_layout(fig)


# ============================================================
# END OF VISUALIZATION MODULE
# ============================================================