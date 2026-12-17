# ============================================================
# AI-BASED TOURIST DESTINATION RECOMMENDATION
# AND TRAVEL INTELLIGENCE SYSTEM
#
# MAIN STREAMLIT APPLICATION
#
# Dashboard Features:
# 1. Tourism Overview
# 2. Destination Statistics
# 3. Popularity Analysis
# 4. Destination Ratings
# 5. Country Distribution
# 6. Tourism Categories
# 7. Destination Performance
# 8. Travel Intelligence
# 9. Navigation to Analytical Pages
# ============================================================

# ============================================================
# 1. IMPORT LIBRARIES
# ============================================================

import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import numpy as np

from pathlib import Path
from html import escape
from textwrap import dedent

import plotly.express as px
import plotly.graph_objects as go

# ============================================================
# 2. IMPORT PROJECT MODULES
# ============================================================

from modules.data_loader import (
    load_all_data,
    validate_datasets
)

from modules.data_preprocessing import (
    preprocess_all_data
)

from modules.destination_analysis import (
    get_destination_summary,
    get_top_rated_destinations,
    get_most_popular_destinations,
    analyze_country_distribution,
    analyze_category_distribution,
    calculate_destination_performance
)

from modules.visualization import (
    create_popularity_chart,
    create_rating_chart,
    create_rating_popularity_scatter,
    create_country_chart,
    create_category_chart,
    create_performance_chart
)

from utils.constants import PROJECT_NAME, PROJECT_VERSION

# ============================================================
# 3. PAGE CONFIGURATION
# ============================================================

st.set_page_config(

    page_title=PROJECT_NAME,

    page_icon="🌍",

    layout="wide",

    initial_sidebar_state="expanded"

)

# ============================================================
# 4. PROJECT DIRECTORY
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

ASSETS_DIR = BASE_DIR / "assets"

CSS_FILE = ASSETS_DIR / "styles.css"

# ============================================================
# 5. LOAD CUSTOM CSS
# ============================================================

def load_custom_css():
    """Load project CSS and apply reliable dashboard-wide styling."""
    external_css = ""

    if CSS_FILE.exists():
        try:
            external_css = CSS_FILE.read_text(encoding="utf-8")
        except OSError as error:
            st.warning(f"Could not read assets/styles.css: {error}")

    dashboard_css = dedent("""        <style>
        .stApp {
            background-color: #f5f8fc;
        }

        .main .block-container {
            max-width: 1450px;
            padding-top: 1.8rem;
            padding-bottom: 1.5rem;
        }

        section[data-testid="stSidebar"] {
            background-color: #102a43;
        }

        section[data-testid="stSidebar"] * {
            color: #ffffff;
        }

        .hero-section {
            background: linear-gradient(120deg, #102a43, #1b4965, #087e8b);
            padding: 36px;
            border-radius: 18px;
            color: #ffffff;
            margin: 0 0 28px 0;
            box-shadow: 0 6px 20px rgba(16, 42, 67, 0.15);
        }

        .hero-title {
            color: #ffffff !important;
            font-size: clamp(24px, 3vw, 34px);
            font-weight: 800;
            line-height: 1.35;
            margin: 0 0 14px 0;
        }

        .hero-text {
            color: #e0f2fe !important;
            font-size: 15px;
            line-height: 1.8;
        }

        .main-title {
            font-size: 32px;
            font-weight: 800;
            color: #102a43;
            margin: 12px 0 5px 0;
        }

        .main-subtitle {
            font-size: 15px;
            color: #627d98;
            margin-bottom: 25px;
            line-height: 1.7;
        }

        .section-heading {
            font-size: 23px;
            font-weight: 750;
            color: #102a43;
            margin-top: 24px;
            margin-bottom: 15px;
        }

        .info-card {
            background: #ffffff;
            padding: 20px;
            border-radius: 12px;
            border-left: 5px solid #087e8b;
            margin-bottom: 12px;
            box-shadow: 0 3px 12px rgba(0, 0, 0, 0.04);
            min-height: 145px;
        }

        .info-card h4 { color: #087e8b; }
        .info-card h3 { color: #102a43; }
        .info-card p { color: #627d98; }

        .footer {
            box-sizing: border-box;
            width: 100%;
            display: block;
            text-align: center;
            color: #627d98 !important;
            background: #ffffff;
            font-size: 13px;
            line-height: 1.8;
            padding: 24px 16px;
            margin: 38px 0 8px 0;
            border-top: 3px solid #087e8b;
            border-radius: 12px 12px 0 0;
            box-shadow: 0 -3px 15px rgba(0, 0, 0, 0.03);
        }

        .footer strong {
            color: #102a43 !important;
            font-size: 15px;
        }

        @media (max-width: 768px) {
            .hero-section { padding: 22px; }
            .hero-title { font-size: 24px; }
            .main-title { font-size: 25px; }
            .section-heading { font-size: 20px; }
            .footer { font-size: 11px; padding: 18px 10px; }
        }
        </style>
    """)

    # External CSS is loaded first; these core rules are applied afterwards
    # so the header/footer styles are always available.
    st.markdown(
        dedent(f"""            <style>
            {external_css}
            </style>
        """),
        unsafe_allow_html=True,
    )
    st.markdown(dashboard_css, unsafe_allow_html=True)

load_custom_css()

# ============================================================
# 6. APPLICATION HEADER
# ============================================================

def display_header():
    """Render the header in an isolated HTML component, not Markdown."""
    header_html = """<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
    html, body { margin: 0; padding: 0; width: 100%; font-family: Arial, sans-serif; }
    .hero-section {
        box-sizing: border-box;
        width: 100%;
        padding: 30px 34px;
        border-radius: 17px;
        color: #ffffff;
        background: linear-gradient(120deg, #102a43, #1b4965, #087e8b);
        box-shadow: 0 6px 20px rgba(16,42,67,.15);
    }
    .hero-title {
        margin: 0 0 13px 0;
        color: #ffffff;
        font-size: 30px;
        line-height: 1.35;
        font-weight: 800;
    }
    .hero-text {
        color: #e0f2fe;
        font-size: 15px;
        line-height: 1.75;
    }
    @media (max-width: 700px) {
        .hero-section { padding: 22px; }
        .hero-title { font-size: 22px; }
        .hero-text { font-size: 13px; }
    }
</style>
</head>
<body>
    <div class="hero-section">
        <div class="hero-title">🌍 AI-Based Tourist Destination Recommendation and Travel Intelligence System</div>
        <div class="hero-text">
            Discover destinations, compare travel experiences, analyze tourism popularity,
            explore travel budgets and receive personalized destination recommendations.
            <br><br>
            An integrated tourism analytics and intelligent recommendation platform.
        </div>
    </div>
</body>
</html>"""
    components.html(header_html, height=205, scrolling=False)

# ============================================================
# 7. SIDEBAR
# ============================================================

def display_sidebar():

    with st.sidebar:

        # Sidebar branding: use native Streamlit elements so HTML is never
        # displayed as literal text in the sidebar.
        st.markdown(
            "<div style='text-align:center; padding:15px 5px;'>",
            unsafe_allow_html=True
        )
        st.markdown(
            "<div style='font-size:45px; text-align:center;'>🌍</div>",
            unsafe_allow_html=True
        )
        st.markdown(
            "<h2 style='color:white; text-align:center; margin:0;'>TOURISM AI</h2>",
            unsafe_allow_html=True
        )
        st.markdown(
            "<p style='color:#bcccdc; font-size:12px; text-align:center; margin-top:4px;'>"
            "Travel Intelligence Platform</p>",
            unsafe_allow_html=True
        )
        st.markdown("</div>", unsafe_allow_html=True)

        st.divider()

        st.markdown("### 📊 Dashboard")

        st.caption(
            "Explore tourism data and destination insights."
        )

        st.divider()

        st.markdown("### 🧭 Analytical Modules")

        st.markdown(
            """
            Use the Pages navigation in the sidebar
            to access the following modules:

            - Destination Explorer
            - Personalized Recommendations
            - Destination Comparison
            - Popularity Analysis
            - Travel Budget Analysis
            - Weather Analysis
            - Attraction Analysis
            - Review Sentiment Analysis
            - Global Tourism Insights
            """
        )

        st.divider()

        st.markdown("### ⚙️ Project Information")

        st.caption(
            f"Version: {PROJECT_VERSION}"
        )

        st.caption(
            "Built using Python and Streamlit."
        )

display_sidebar()

# ============================================================
# 8. LOAD DATASETS
# ============================================================

@st.cache_data(show_spinner=False)
def get_project_data():

    raw_datasets = load_all_data()

    cleaned_datasets = preprocess_all_data(
        raw_datasets
    )

    return cleaned_datasets

# ============================================================
# 9. DATA LOADING AND ERROR HANDLING
# ============================================================

try:

    with st.spinner(
        "Loading tourism datasets and preparing dashboard..."
    ):

        datasets = get_project_data()

    destinations = datasets["destinations"]

    attractions = datasets["attractions"]

    weather = datasets["weather"]

    travel_costs = datasets["travel_costs"]

    accommodation = datasets["accommodation"]

    activities = datasets["activities"]

    reviews = datasets["reviews"]

    transport = datasets["transport"]

    categories = datasets["categories"]

    comparison_scores = datasets["comparison_scores"]

except Exception as error:

    st.error(
        "Unable to load the tourism datasets."
    )

    st.exception(error)

    st.info(
        """
        Please check the following:

        1. All CSV files must be inside the dataset folder.
        2. CSV filenames must match data_loader.py.
        3. The modules folder must contain __init__.py.
        4. Install all dependencies from requirements.txt.
        """
    )

    st.stop()

# ============================================================
# 10. DATA VALIDATION
# ============================================================

validation_data = validate_datasets(
    datasets
)

# ============================================================
# 11. DASHBOARD TITLE
# ============================================================

display_header()

st.markdown(
    '<div class="main-title">Tourism Intelligence Dashboard</div>',
    unsafe_allow_html=True
)

st.markdown(

    """
    <div class="main-subtitle">

        Explore destinations, discover travel opportunities
        and understand tourism trends through interactive analytics.

    </div>
    """,

    unsafe_allow_html=True

)

# ============================================================
# 12. DASHBOARD FILTERS
# ============================================================

st.markdown(
    "### 🔎 Explore Destinations"
)

filter_col1, filter_col2, filter_col3 = st.columns(3)

with filter_col1:

    country_options = [
        "All Countries"
    ] + sorted(
        destinations["country"]
        .dropna()
        .unique()
        .tolist()
    )

    selected_country = st.selectbox(
        "Select Country",
        country_options
    )

with filter_col2:

    category_options = [
        "All Categories"
    ] + sorted(
        destinations["primary_category"]
        .dropna()
        .unique()
        .tolist()
    )

    selected_category = st.selectbox(
        "Select Destination Category",
        category_options
    )

with filter_col3:

    minimum_rating = st.slider(
        "Minimum Destination Rating",
        min_value=0.0,
        max_value=5.0,
        value=0.0,
        step=0.5
    )

# ============================================================
# 13. APPLY FILTERS
# ============================================================

filtered_destinations = destinations.copy()

if selected_country != "All Countries":

    filtered_destinations = filtered_destinations[
        filtered_destinations["country"]
        == selected_country
    ]

if selected_category != "All Categories":

    filtered_destinations = filtered_destinations[
        filtered_destinations["primary_category"]
        == selected_category
    ]

filtered_destinations = filtered_destinations[
    filtered_destinations["average_rating_5"]
    >= minimum_rating
]

# ============================================================
# 14. DASHBOARD METRICS
# ============================================================

st.markdown(
    '<div class="section-heading">📈 Tourism Overview</div>',
    unsafe_allow_html=True
)

if filtered_destinations.empty:

    st.warning(
        "No destinations match the selected filters."
    )

    st.stop()

total_destinations = len(
    filtered_destinations
)

total_countries = (
    filtered_destinations["country"].nunique()
)

total_categories = (
    filtered_destinations["primary_category"].nunique()
)

average_rating = (
    filtered_destinations["average_rating_5"].mean()
)

average_popularity = (
    filtered_destinations["popularity_index_100"].mean()
)

average_budget = (
    filtered_destinations["average_daily_budget_usd"].mean()
)

metric_col1, metric_col2, metric_col3 = st.columns(3)

with metric_col1:

    st.metric(
        label="🌍 Destinations",
        value=f"{total_destinations:,}",
        help="Number of destinations matching the selected filters."
    )

with metric_col2:

    st.metric(
        label="🗺️ Countries",
        value=f"{total_countries:,}"
    )

with metric_col3:

    st.metric(
        label="🏷️ Tourism Categories",
        value=f"{total_categories:,}"
    )

metric_col4, metric_col5, metric_col6 = st.columns(3)

with metric_col4:

    st.metric(
        label="⭐ Average Rating",
        value=f"{average_rating:.2f}/5"
    )

with metric_col5:

    st.metric(
        label="🔥 Average Popularity",
        value=f"{average_popularity:.1f}/100"
    )

with metric_col6:

    st.metric(
        label="💰 Average Daily Budget",
        value=f"${average_budget:.2f}"
    )

# ============================================================
# 15. TOP RATED DESTINATIONS
# ============================================================

st.markdown(
    '<div class="section-heading">⭐ Top Rated Destinations</div>',
    unsafe_allow_html=True
)

top_rated = get_top_rated_destinations(
    filtered_destinations,
    limit=10
)

if not top_rated.empty:

    col1, col2 = st.columns(
        [1.4, 1]
    )

    with col1:

        st.plotly_chart(

            create_rating_chart(
                filtered_destinations,
                limit=10
            ),

            use_container_width=True

        )

    with col2:

        display_columns = [
            "destination_name",
            "country",
            "average_rating_5"
        ]

        available_columns = [
            col for col in display_columns
            if col in top_rated.columns
        ]

        st.dataframe(

            top_rated[available_columns],

            use_container_width=True,

            hide_index=True

        )

# ============================================================
# 16. MOST POPULAR DESTINATIONS
# ============================================================

st.markdown(
    '<div class="section-heading">🔥 Most Popular Destinations</div>',
    unsafe_allow_html=True
)

top_popular = get_most_popular_destinations(
    filtered_destinations,
    limit=10
)

col1, col2 = st.columns(
    [1.4, 1]
)

with col1:

    st.plotly_chart(

        create_popularity_chart(
            filtered_destinations,
            limit=10
        ),

        use_container_width=True

    )

with col2:

    if not top_popular.empty:

        display_columns = [
            "destination_name",
            "country",
            "popularity_index_100"
        ]

        available_columns = [
            col for col in display_columns
            if col in top_popular.columns
        ]

        st.dataframe(

            top_popular[available_columns],

            use_container_width=True,

            hide_index=True

        )

# ============================================================
# 17. COUNTRY-WISE TOURISM DISTRIBUTION
# ============================================================

st.markdown(
    '<div class="section-heading">🌐 Country-Wise Tourism Distribution</div>',
    unsafe_allow_html=True
)

country_col1, country_col2 = st.columns(2)

with country_col1:

    st.plotly_chart(

        create_country_chart(
            filtered_destinations
        ),

        use_container_width=True

    )

with country_col2:

    country_distribution = analyze_country_distribution(
        filtered_destinations
    )

    st.dataframe(

        country_distribution,

        use_container_width=True,

        hide_index=True

    )

# ============================================================
# 18. TOURISM CATEGORY ANALYSIS
# ============================================================

st.markdown(
    '<div class="section-heading">🏷️ Tourism Category Analysis</div>',
    unsafe_allow_html=True
)

category_col1, category_col2 = st.columns(2)

with category_col1:

    st.plotly_chart(

        create_category_chart(
            filtered_destinations
        ),

        use_container_width=True

    )

with category_col2:

    category_distribution = analyze_category_distribution(
        filtered_destinations
    )

    st.dataframe(

        category_distribution,

        use_container_width=True,

        hide_index=True

    )

# ============================================================
# 19. RATING VS POPULARITY ANALYSIS
# ============================================================

st.markdown(
    '<div class="section-heading">📊 Rating vs Popularity Analysis</div>',
    unsafe_allow_html=True
)

st.markdown(

    """
    This analysis explores the relationship between
    destination popularity and average ratings.

    It helps identify destinations that are both highly
    rated and widely recognized.
    """

)

st.plotly_chart(

    create_rating_popularity_scatter(
        filtered_destinations
    ),

    use_container_width=True

)

# ============================================================
# 20. DESTINATION PERFORMANCE ANALYSIS
# ============================================================

st.markdown(
    '<div class="section-heading">🏆 Destination Performance Analysis</div>',
    unsafe_allow_html=True
)

performance_data = calculate_destination_performance(
    filtered_destinations
)

if not performance_data.empty:

    st.plotly_chart(

        create_performance_chart(
            performance_data,
            limit=15
        ),

        use_container_width=True

    )

    st.dataframe(

        performance_data.head(15),

        use_container_width=True,

        hide_index=True

    )

# ============================================================
# 21. TRAVEL INTELLIGENCE SUMMARY
# ============================================================

st.markdown(
    '<div class="section-heading">🧭 Travel Intelligence Summary</div>',
    unsafe_allow_html=True
)

best_rated_destination = (
    filtered_destinations
    .sort_values(by="average_rating_5", ascending=False)
    .iloc[0]
)

most_popular_destination = (
    filtered_destinations
    .sort_values(by="popularity_index_100", ascending=False)
    .iloc[0]
)

most_affordable_destination = (
    filtered_destinations
    .sort_values(by="average_daily_budget_usd", ascending=True)
    .iloc[0]
)


def render_travel_summary_card(title, destination_name, country, metric_label, metric_value):
    """Render one summary card in an isolated HTML component."""
    safe_title = escape(str(title))
    safe_destination = escape(str(destination_name))
    safe_country = escape(str(country))
    safe_metric_label = escape(str(metric_label))
    safe_metric_value = escape(str(metric_value))

    card_html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
    html, body {{
        margin: 0;
        padding: 0;
        width: 100%;
        font-family: Arial, sans-serif;
        background: transparent;
    }}
    .summary-card {{
        box-sizing: border-box;
        width: 100%;
        min-height: 165px;
        padding: 19px 18px;
        background: #ffffff;
        border: 1px solid #e5edf3;
        border-left: 5px solid #087e8b;
        border-radius: 13px;
        box-shadow: 0 3px 12px rgba(16, 42, 67, 0.07);
        color: #627d98;
    }}
    .summary-card h4 {{
        margin: 0 0 12px 0;
        color: #087e8b;
        font-size: 15px;
        font-weight: 700;
    }}
    .summary-card h3 {{
        margin: 0 0 12px 0;
        color: #102a43;
        font-size: 23px;
        line-height: 1.3;
        overflow-wrap: anywhere;
    }}
    .summary-card p {{
        margin: 6px 0;
        color: #627d98;
        font-size: 13px;
        line-height: 1.5;
    }}
</style>
</head>
<body>
    <div class="summary-card">
        <h4>{safe_title}</h4>
        <h3>{safe_destination}</h3>
        <p>Country: {safe_country}</p>
        <p>{safe_metric_label}: {safe_metric_value}</p>
    </div>
</body>
</html>"""
    components.html(card_html, height=180, scrolling=False)


summary_col1, summary_col2, summary_col3 = st.columns(3)

with summary_col1:
    render_travel_summary_card(
        "⭐ Highest Rated",
        best_rated_destination["destination_name"],
        best_rated_destination["country"],
        "Rating",
        f"{best_rated_destination['average_rating_5']:.2f}/5"
    )

with summary_col2:
    render_travel_summary_card(
        "🔥 Most Popular",
        most_popular_destination["destination_name"],
        most_popular_destination["country"],
        "Popularity",
        f"{most_popular_destination['popularity_index_100']:.1f}/100"
    )

with summary_col3:
    render_travel_summary_card(
        "💰 Most Affordable",
        most_affordable_destination["destination_name"],
        most_affordable_destination["country"],
        "Daily Budget",
        f"${most_affordable_destination['average_daily_budget_usd']:.2f}"
    )

# ============================================================
# 22. DATASET INFORMATION
# ============================================================

with st.expander(
    "📁 View Dataset Information and Validation"
):

    st.markdown(
        "### Dataset Validation"
    )

    st.dataframe(

        validation_data,

        use_container_width=True,

        hide_index=True

    )

    st.markdown(
        "### Dataset Record Counts"
    )

    dataset_count_data = pd.DataFrame({

        "Dataset": [

            "Destinations",

            "Attractions",

            "Monthly Weather",

            "Travel Costs",

            "Accommodation",

            "Activities",

            "Sample Reviews",

            "Transport Access",

            "Destination Categories",

            "Comparison Scores"

        ],

        "Records": [

            len(destinations),

            len(attractions),

            len(weather),

            len(travel_costs),

            len(accommodation),

            len(activities),

            len(reviews),

            len(transport),

            len(categories),

            len(comparison_scores)

        ]

    })

    st.dataframe(

        dataset_count_data,

        use_container_width=True,

        hide_index=True

    )

# ============================================================
# 23. DOWNLOAD FILTERED DESTINATION DATA
# ============================================================

st.markdown(
    '<div class="section-heading">📥 Download Destination Data</div>',
    unsafe_allow_html=True
)

csv_data = filtered_destinations.to_csv(
    index=False
).encode("utf-8")

st.download_button(

    label="⬇️ Download Filtered Destinations CSV",

    data=csv_data,

    file_name="tourism_destination_analysis.csv",

    mime="text/csv",

    use_container_width=False

)

# ============================================================
# 24. DATASET DISCLAIMER
# ============================================================

st.info(

    """
    **Data Disclaimer**

    This project uses an illustrative tourism dataset for
    demonstration and analytical purposes.

    Popularity, destination ratings, travel budgets, weather,
    accommodation and transport figures are indicative estimates,
    not verified real-time tourism statistics.

    Review records are synthetic examples and should not be
    interpreted as genuine visitor feedback.

    Always verify current travel prices, local conditions,
    safety information and travel requirements before planning
    a real trip.
    """

)

# ============================================================
# 25. PROFESSIONAL DASHBOARD FOOTER
# ============================================================

footer_html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
    html, body {{
        margin: 0;
        padding: 0;
        width: 100%;
        font-family: Arial, sans-serif;
        background: transparent;
    }}
    .footer {{
        box-sizing: border-box;
        width: 100%;
        padding: 21px 14px;
        text-align: center;
        color: #627d98;
        background: #ffffff;
        border-top: 3px solid #087e8b;
        border-radius: 12px 12px 0 0;
        font-size: 13px;
        line-height: 1.75;
    }}
    .footer strong {{
        color: #102a43;
        font-size: 15px;
    }}
</style>
</head>
<body>
    <div class="footer">
        <strong>🌍 {PROJECT_NAME}</strong>
        <br><br>
        Intelligent Tourism Analytics | Destination Recommendation | Travel Intelligence
        <br><br>
        Version {PROJECT_VERSION}
        <br><br>
        Developed using Python, Streamlit, Pandas, Scikit-learn and Plotly.
        <br><br>
        © 2026 Tourism Intelligence Platform. All Rights Reserved.
    </div>
</body>
</html>"""

components.html(footer_html, height=190, scrolling=False)

# END OF MAIN APPLICATION
# ============================================================
