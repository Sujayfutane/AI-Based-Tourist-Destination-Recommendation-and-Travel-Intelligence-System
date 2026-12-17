# ============================================================
# AI-BASED TOURIST DESTINATION RECOMMENDATION
# AND TRAVEL INTELLIGENCE SYSTEM
#
# MODEL 1: CONTENT-BASED RECOMMENDATION MODEL
#
# Algorithm:
# StandardScaler + Nearest Neighbors + Cosine Similarity
# ============================================================

import pandas as pd
import numpy as np

from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import NearestNeighbors


# ============================================================
# 1. MODEL FEATURE CONFIGURATION
# ============================================================

MODEL_FEATURES = [
    "average_rating_5",
    "popularity_index_100",
    "scenic_score_10",
    "heritage_score_10",
    "food_score_10",
    "adventure_score_10",
    "family_friendly_score_10",
    "safety_perception_score_10",
    "average_daily_budget_usd"
]


# ============================================================
# 2. RECOMMENDATION MODEL CLASS
# ============================================================

class DestinationRecommendationModel:

    def __init__(self, n_neighbors=10):

        self.n_neighbors = n_neighbors

        self.scaler = StandardScaler()

        self.model = NearestNeighbors(
            metric="cosine",
            algorithm="brute"
        )

        self.destination_data = None
        self.feature_matrix = None

        self.is_trained = False


    # ========================================================
    # 3. PREPARE MODEL DATA
    # ========================================================

    def prepare_data(self, destinations):

        if destinations is None or destinations.empty:

            raise ValueError(
                "Destination dataset is empty."
            )

        data = destinations.copy()

        available_features = [
            column
            for column in MODEL_FEATURES
            if column in data.columns
        ]

        if len(available_features) < 4:

            raise ValueError(
                "Insufficient destination features "
                "for recommendation model."
            )

        for column in available_features:

            data[column] = pd.to_numeric(
                data[column],
                errors="coerce"
            )

            data[column] = data[column].fillna(
                data[column].median()
            )

        self.destination_data = data.reset_index(drop=True)

        self.selected_features = available_features

        return self.destination_data


    # ========================================================
    # 4. TRAIN MODEL
    # ========================================================

    def train(self, destinations):

        data = self.prepare_data(destinations)

        feature_data = data[
            self.selected_features
        ].copy()

        # Log transform budget so that large cost differences
        # do not dominate the distance calculation.

        if "average_daily_budget_usd" in feature_data.columns:

            feature_data["average_daily_budget_usd"] = np.log1p(
                feature_data["average_daily_budget_usd"].clip(
                    lower=0
                )
            )

        self.feature_matrix = self.scaler.fit_transform(
            feature_data
        )

        self.model.fit(self.feature_matrix)

        self.is_trained = True

        return {
            "status": "success",
            "records_used": len(data),
            "features_used": self.selected_features,
            "algorithm": "Nearest Neighbors with Cosine Distance"
        }


    # ========================================================
    # 5. GET SIMILAR DESTINATIONS
    # ========================================================

    def recommend_similar_destinations(
        self,
        destination_name,
        number_of_recommendations=5
    ):

        if not self.is_trained:

            raise RuntimeError(
                "Train the recommendation model first."
            )

        if "destination_name" not in self.destination_data.columns:

            raise ValueError(
                "destination_name column is missing."
            )

        matching_rows = self.destination_data[
            self.destination_data["destination_name"].str.lower()
            == destination_name.lower()
        ]

        if matching_rows.empty:

            raise ValueError(
                f"Destination '{destination_name}' not found."
            )

        destination_index = matching_rows.index[0]

        number_of_recommendations = min(
            number_of_recommendations,
            len(self.destination_data) - 1
        )

        if number_of_recommendations <= 0:

            return pd.DataFrame()

        distances, indices = self.model.kneighbors(
            [self.feature_matrix[destination_index]],
            n_neighbors=number_of_recommendations + 1
        )

        recommendations = []

        for distance, index in zip(
            distances[0],
            indices[0]
        ):

            if index == destination_index:
                continue

            row = self.destination_data.iloc[index]

            similarity = max(
                0,
                (1 - distance) * 100
            )

            recommendations.append({

                "destination_id": row.get(
                    "destination_id"
                ),

                "destination_name": row.get(
                    "destination_name"
                ),

                "country": row.get(
                    "country"
                ),

                "primary_category": row.get(
                    "primary_category"
                ),

                "average_rating_5": row.get(
                    "average_rating_5"
                ),

                "popularity_index_100": row.get(
                    "popularity_index_100"
                ),

                "average_daily_budget_usd": row.get(
                    "average_daily_budget_usd"
                ),

                "similarity_score": round(
                    similarity,
                    2
                )

            })

        return pd.DataFrame(recommendations).sort_values(
            by="similarity_score",
            ascending=False
        ).reset_index(drop=True)


    # ========================================================
    # 6. RECOMMEND BY TOURIST PREFERENCES
    # ========================================================

    def recommend_by_preferences(
        self,
        preferred_interest="Nature",
        maximum_budget=None,
        minimum_rating=0,
        traveler_type="Solo",
        number_of_recommendations=10
    ):

        if not self.is_trained:

            raise RuntimeError(
                "Train the recommendation model first."
            )

        data = self.destination_data.copy()

        if maximum_budget is not None:

            data = data[
                data["average_daily_budget_usd"]
                <= maximum_budget
            ]

        data = data[
            data["average_rating_5"]
            >= minimum_rating
        ]

        if data.empty:

            return pd.DataFrame()

        # Interest-based weighting.

        interest_weights = {

            "Nature": {
                "scenic_score_10": 0.35,
                "adventure_score_10": 0.20
            },

            "Adventure": {
                "adventure_score_10": 0.45,
                "scenic_score_10": 0.15
            },

            "Heritage": {
                "heritage_score_10": 0.45,
                "average_rating_5": 0.10
            },

            "Food": {
                "food_score_10": 0.45,
                "average_rating_5": 0.10
            },

            "Family": {
                "family_friendly_score_10": 0.40,
                "safety_perception_score_10": 0.20
            },

            "Beach": {
                "scenic_score_10": 0.30,
                "food_score_10": 0.10
            },

            "Culture": {
                "heritage_score_10": 0.30,
                "food_score_10": 0.20
            },

            "Spiritual": {
                "heritage_score_10": 0.35,
                "safety_perception_score_10": 0.15
            }

        }

        selected_weights = interest_weights.get(
            preferred_interest,
            interest_weights["Nature"]
        )

        # Default weights.

        weights = {

            "average_rating_5": 0.15,
            "popularity_index_100": 0.15,
            "scenic_score_10": 0.15,
            "heritage_score_10": 0.10,
            "food_score_10": 0.10,
            "adventure_score_10": 0.10,
            "family_friendly_score_10": 0.10,
            "safety_perception_score_10": 0.05

        }

        for feature, weight in selected_weights.items():

            weights[feature] = (
                weights.get(feature, 0) + weight
            )

        # Normalize scores to a 0-100 scale.

        scores = []

        for _, row in data.iterrows():

            total_score = 0
            total_weight = 0

            for feature, weight in weights.items():

                if feature not in data.columns:
                    continue

                value = pd.to_numeric(
                    row[feature],
                    errors="coerce"
                )

                if pd.isna(value):
                    continue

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

                total_score += (
                    normalized_value * weight
                )

                total_weight += weight

            final_score = (
                total_score / total_weight
                if total_weight > 0
                else 0
            )

            scores.append(final_score)

        data["recommendation_score"] = scores

        data["traveler_type"] = traveler_type

        data["preferred_interest"] = preferred_interest

        data = data.sort_values(
            by="recommendation_score",
            ascending=False
        )

        return data.head(
            number_of_recommendations
        ).reset_index(drop=True)


# ============================================================
# 7. CONVENIENCE FUNCTION
# ============================================================

def build_recommendation_model(destinations):

    model = DestinationRecommendationModel()

    training_result = model.train(destinations)

    return model, training_result


# ============================================================
# END OF RECOMMENDATION MODEL
# ============================================================