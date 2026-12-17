# ============================================================
# AI-BASED TOURIST DESTINATION RECOMMENDATION
# AND TRAVEL INTELLIGENCE SYSTEM
#
# MODEL 3: TOURIST REVIEW SENTIMENT MODEL
#
# Algorithms:
# TextBlob Sentiment Analysis
# Optional TF-IDF + Logistic Regression
# ============================================================

import pandas as pd
import numpy as np

from textblob import TextBlob

from sklearn.feature_extraction.text import TfidfVectorizer

from sklearn.linear_model import LogisticRegression

from sklearn.pipeline import Pipeline

from sklearn.model_selection import train_test_split

from sklearn.metrics import (
    accuracy_score,
    classification_report
)


# ============================================================
# 1. SENTIMENT CLASSIFICATION
# ============================================================

def classify_sentiment(polarity):

    if polarity > 0.05:

        return "Positive"

    elif polarity < -0.05:

        return "Negative"

    else:

        return "Neutral"


# ============================================================
# 2. ANALYZE SINGLE REVIEW
# ============================================================

def analyze_single_review(review_text):

    if not isinstance(review_text, str):

        raise ValueError(
            "Review text must be a string."
        )

    if not review_text.strip():

        raise ValueError(
            "Review text cannot be empty."
        )

    analysis = TextBlob(review_text)

    polarity = analysis.sentiment.polarity

    subjectivity = analysis.sentiment.subjectivity

    sentiment = classify_sentiment(
        polarity
    )

    return {

        "review_text": review_text,

        "polarity": round(
            polarity,
            4
        ),

        "subjectivity": round(
            subjectivity,
            4
        ),

        "sentiment": sentiment

    }


# ============================================================
# 3. ANALYZE MULTIPLE REVIEWS
# ============================================================

def analyze_multiple_reviews(
    reviews,
    text_column="review_text"
):

    if reviews is None or reviews.empty:

        return pd.DataFrame()

    if text_column not in reviews.columns:

        raise ValueError(
            f"Review text column '{text_column}' "
            "does not exist. The current synthetic "
            "review dataset has no actual review text."
        )

    result = reviews.copy()

    result = result.dropna(
        subset=[text_column]
    )

    if result.empty:

        return pd.DataFrame()

    analysis_results = result[
        text_column
    ].apply(
        analyze_single_review
    )

    sentiment_data = pd.DataFrame(
        analysis_results.tolist(),
        index=result.index
    )

    result["polarity"] = sentiment_data[
        "polarity"
    ]

    result["subjectivity"] = sentiment_data[
        "subjectivity"
    ]

    result["analyzed_sentiment"] = sentiment_data[
        "sentiment"
    ]

    return result.reset_index(drop=True)


# ============================================================
# 4. SENTIMENT DISTRIBUTION
# ============================================================

def get_sentiment_distribution(df):

    if df is None or df.empty:

        return pd.DataFrame()

    sentiment_column = (
        "analyzed_sentiment"
        if "analyzed_sentiment" in df.columns
        else "sentiment_label"
    )

    if sentiment_column not in df.columns:

        return pd.DataFrame()

    return (
        df.groupby(sentiment_column)
        .size()
        .reset_index(name="review_count")
        .rename(
            columns={
                sentiment_column: "sentiment"
            }
        )
    )


# ============================================================
# 5. DESTINATION SENTIMENT SUMMARY
# ============================================================

def get_destination_sentiment_summary(df):

    if df is None or df.empty:

        return pd.DataFrame()

    if "destination_id" not in df.columns:

        return pd.DataFrame()

    sentiment_column = (
        "analyzed_sentiment"
        if "analyzed_sentiment" in df.columns
        else "sentiment_label"
    )

    if sentiment_column not in df.columns:

        return pd.DataFrame()

    summary = (
        df.groupby("destination_id")
        .agg(
            total_reviews=(
                sentiment_column,
                "count"
            )
        )
        .reset_index()
    )

    sentiment_counts = pd.crosstab(
        df["destination_id"],
        df[sentiment_column]
    ).reset_index()

    summary = summary.merge(
        sentiment_counts,
        on="destination_id",
        how="left"
    )

    if "Positive" in summary.columns:

        summary["positive_percentage"] = (
            summary["Positive"]
            / summary["total_reviews"]
        ) * 100

    if "Negative" in summary.columns:

        summary["negative_percentage"] = (
            summary["Negative"]
            / summary["total_reviews"]
        ) * 100

    if "Neutral" in summary.columns:

        summary["neutral_percentage"] = (
            summary["Neutral"]
            / summary["total_reviews"]
        ) * 100

    return summary


# ============================================================
# 6. TRAIN SUPERVISED SENTIMENT MODEL
# ============================================================

class TouristSentimentClassifier:

    def __init__(self):

        self.model = Pipeline([

            (
                "tfidf",

                TfidfVectorizer(
                    max_features=5000,
                    ngram_range=(1, 2),
                    stop_words="english"
                )
            ),

            (
                "classifier",

                LogisticRegression(
                    max_iter=1000,
                    class_weight="balanced"
                )
            )

        ])

        self.is_trained = False

        self.accuracy = None


    # ========================================================
    # 7. TRAIN MODEL
    # ========================================================

    def train(
        self,
        df,
        text_column="review_text",
        label_column="sentiment_label"
    ):

        if df is None or df.empty:

            raise ValueError(
                "Training dataset is empty."
            )

        if text_column not in df.columns:

            raise ValueError(
                "Actual review text is missing. "
                "Provide a dataset containing "
                "genuine review text."
            )

        if label_column not in df.columns:

            raise ValueError(
                "Sentiment label column is missing."
            )

        training_data = df[
            [text_column, label_column]
        ].dropna().copy()

        training_data[text_column] = (
            training_data[text_column]
            .astype(str)
            .str.strip()
        )

        training_data = training_data[
            training_data[text_column] != ""
        ]

        if training_data.empty:

            raise ValueError(
                "No valid review text available."
            )

        if training_data[label_column].nunique() < 2:

            raise ValueError(
                "At least two sentiment classes are "
                "required to train the classifier."
            )

        X = training_data[text_column]

        y = training_data[label_column]

        # Stratification requires sufficient samples
        # in every class.

        class_counts = y.value_counts()

        can_stratify = (
            len(class_counts) >= 2
            and class_counts.min() >= 2
        )

        if len(training_data) >= 10 and can_stratify:

            X_train, X_test, y_train, y_test = (
                train_test_split(
                    X,
                    y,
                    test_size=0.20,
                    random_state=42,
                    stratify=y
                )
            )

            self.model.fit(
                X_train,
                y_train
            )

            predictions = self.model.predict(
                X_test
            )

            self.accuracy = accuracy_score(
                y_test,
                predictions
            )

            self.is_trained = True

            report = classification_report(
                y_test,
                predictions,
                zero_division=0
            )

            return {

                "status": "success",

                "accuracy": round(
                    self.accuracy,
                    4
                ),

                "classification_report": report,

                "training_records": len(X_train),

                "testing_records": len(X_test)

            }

        # Small datasets can be fitted for demonstration,
        # but cannot support a meaningful held-out evaluation.

        self.model.fit(X, y)

        self.is_trained = True

        self.accuracy = None

        return {

            "status": "trained_without_holdout_evaluation",

            "accuracy": None,

            "training_records": len(X),

            "testing_records": 0,

            "message": (
                "The dataset is too small or class counts "
                "are insufficient for a reliable "
                "train/test evaluation."
            )

        }


    # ========================================================
    # 8. PREDICT SENTIMENT
    # ========================================================

    def predict(self, review_text):

        if not self.is_trained:

            raise RuntimeError(
                "Train the sentiment model first."
            )

        if not isinstance(review_text, str):

            raise ValueError(
                "Review text must be a string."
            )

        if not review_text.strip():

            raise ValueError(
                "Review text cannot be empty."
            )

        prediction = self.model.predict(
            [review_text]
        )[0]

        probabilities = self.model.predict_proba(
            [review_text]
        )[0]

        confidence = float(
            np.max(probabilities)
        )

        return {

            "review_text": review_text,

            "predicted_sentiment": prediction,

            "confidence": round(
                confidence * 100,
                2
            )

        }


# ============================================================
# 9. SENTIMENT ANALYSIS SUMMARY
# ============================================================

def generate_sentiment_report(df):

    if df is None or df.empty:

        return {}

    distribution = get_sentiment_distribution(df)

    destination_summary = (
        get_destination_sentiment_summary(df)
    )

    report = {

        "total_records": len(df),

        "sentiment_distribution": distribution,

        "destination_summary": destination_summary

    }

    return report


# ============================================================
# END OF SENTIMENT MODEL
# ============================================================