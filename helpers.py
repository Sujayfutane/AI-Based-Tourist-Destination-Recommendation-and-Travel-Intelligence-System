# ============================================================
# GENERAL HELPER FUNCTIONS
# ============================================================

import pandas as pd


def format_currency(value):

    return f"${value:,.2f}"


def calculate_percentage(part, total):

    if total == 0:

        return 0

    return round((part / total) * 100, 2)


def get_top_destinations(df, column, count=10):

    return df.sort_values(
        by=column,
        ascending=False
    ).head(count)


def search_destinations(df, search_text):

    if not search_text:

        return df

    search_text = search_text.lower()

    mask = (

        df["destination_name"]
        .astype(str)
        .str.lower()
        .str.contains(search_text, na=False)

        |

        df["country"]
        .astype(str)
        .str.lower()
        .str.contains(search_text, na=False)

    )

    return df[mask]


def export_dataframe(df, filename):

    return df.to_csv(
        index=False
    ).encode("utf-8")