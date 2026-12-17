# ============================================================
# AI-BASED TOURIST DESTINATION RECOMMENDATION
# AND TRAVEL INTELLIGENCE SYSTEM
#
# MODULE: SENTIMENT ANALYSIS
# ============================================================

import pandas as pd
import numpy as np

from textblob import TextBlob


# ============================================================
# SENTIMENT DISTRIBUTION
# ============================================================

def sentiment_distribution(reviews):

    result = (

        reviews.groupby("sentiment_label")

        .size()

        .reset_index(name="review_count")

    )

    return result


# ============================================================
# DESTINATION REVIEW RATINGS
# ============================================================

def destination_review_ratings(reviews):

    result = (

        reviews.groupby("destination_id")

        .agg(

            average_review_rating=(

                "rating_1_5",

                "mean"

            ),

            total_reviews=(

                "review_id",

                "count"

            )

        )

        .reset_index()

    )

    return result.sort_values(
        "average_review_rating",
        ascending=False
    )


# ============================================================
# TRAVELER TYPE ANALYSIS
# ============================================================

def traveler_type_analysis(reviews):

    result = (

        reviews.groupby("traveler_type")

        .agg(

            average_rating=(

                "rating_1_5",

                "mean"

            ),

            review_count=(

                "review_id",

                "count"

            )

        )

        .reset_index()

    )

    return result


# ============================================================
# REVIEW TOPIC ANALYSIS
# ============================================================

def review_topic_analysis(reviews):

    result = (

        reviews.groupby("review_topic")

        .agg(

            average_rating=(

                "rating_1_5",

                "mean"

            ),

            review_count=(

                "review_id",

                "count"

            )

        )

        .reset_index()

    )

    return result.sort_values(
        "average_rating",
        ascending=False
    )


# ============================================================
# TEXT SENTIMENT ANALYSIS
# ============================================================

def analyse_review_text(text):

    if not isinstance(text, str) or not text.strip():

        return {

            "polarity": 0,

            "subjectivity": 0,

            "sentiment": "Neutral"

        }

    analysis = TextBlob(text).sentiment

    polarity = analysis.polarity

    if polarity > 0.1:

        sentiment = "Positive"

    elif polarity < -0.1:

        sentiment = "Negative"

    else:

        sentiment = "Neutral"

    return {

        "polarity": round(polarity, 3),

        "subjectivity": round(
            analysis.subjectivity, 3
        ),

        "sentiment": sentiment

    }


# ============================================================
# ADD SENTIMENT SCORES TO TEXT DATA
# ============================================================

def analyse_review_dataset(reviews, text_column):

    result = reviews.copy()

    sentiment_results = result[
        text_column
    ].apply(analyse_review_text)

    result["text_polarity"] = sentiment_results.apply(
        lambda x: x["polarity"]
    )

    result["text_subjectivity"] = sentiment_results.apply(
        lambda x: x["subjectivity"]
    )

    result["calculated_sentiment"] = sentiment_results.apply(
        lambda x: x["sentiment"]
    )

    return result


# ============================================================
# COMPLETE SENTIMENT ANALYSIS
# ============================================================

def perform_sentiment_analysis(reviews):

    return {

        "sentiment_distribution":
            sentiment_distribution(reviews),

        "destination_ratings":
            destination_review_ratings(reviews),

        "traveler_analysis":
            traveler_type_analysis(reviews),

        "topic_analysis":
            review_topic_analysis(reviews)

    }