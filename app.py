"""Interactive Streamlit dashboard for EduPro learner and enrollment analysis."""

from __future__ import annotations

import os
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from analysis import (
    AGE_GROUP_ORDER,
    age_group,
    filtered_enrollments,
    learner_activity,
    load_data,
)
from export_utils import enrollment_summary_csv, executive_summary_pptx


ROOT = Path(__file__).resolve().parent
DEFAULT_DATA_PATH = ROOT / "data" / "EduPro Online Platform.xlsx"
DATA_PATH = Path(os.environ.get("EDUPRO_DATA_PATH", str(DEFAULT_DATA_PATH)))

st.set_page_config(
    page_title="EduPro | Learner Insights",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    :root {
        --edupro-navy: #142b4a;
        --edupro-blue: #2563a6;
        --edupro-teal: #0f9d91;
        --edupro-ink: #26364b;
        --edupro-muted: #64748b;
        --edupro-line: #e4eaf2;
        --edupro-surface: #ffffff;
    }
    .stApp {
        background:
            radial-gradient(ellipse at 85% 0%, rgba(37, 99, 166, 0.055), transparent 34rem),
            #f7f9fc;
        color: var(--edupro-ink);
    }
    .block-container {padding-top: 2rem; padding-bottom: 3rem; max-width: 1440px;}
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #f0f5fa 0%, #f8fafc 100%);
        border-right: 1px solid var(--edupro-line);
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: var(--edupro-muted);
    }
    .edupro-hero {
        position: relative;
        overflow: hidden;
        padding: 1.8rem 2rem;
        margin: 0 0 1.4rem 0;
        border: 1px solid rgba(255,255,255,0.12);
        border-radius: 1.1rem;
        color: #ffffff;
        background: linear-gradient(115deg, #142b4a 0%, #1b4770 62%, #167f83 120%);
        box-shadow: 0 14px 34px rgba(20, 43, 74, 0.13);
    }
    .edupro-hero:after {
        content: "";
        position: absolute;
        width: 18rem;
        height: 18rem;
        right: -5rem;
        top: -10rem;
        border: 1px solid rgba(255,255,255,0.14);
        border-radius: 50%;
        box-shadow: 0 0 0 2rem rgba(255,255,255,0.035), 0 0 0 4rem rgba(255,255,255,0.025);
    }
    .edupro-eyebrow {
        margin: 0 0 0.45rem 0;
        color: #a9e3df;
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.14em;
        text-transform: uppercase;
    }
    .edupro-hero h1 {
        margin: 0;
        color: #ffffff;
        font-size: clamp(1.8rem, 3vw, 2.45rem);
        font-weight: 700;
        letter-spacing: -0.035em;
        line-height: 1.15;
    }
    .edupro-hero p {
        max-width: 52rem;
        margin: 0.65rem 0 0 0;
        color: #d7e5f2;
        font-size: 0.98rem;
    }
    [data-testid="stMetric"] {
        min-height: 7rem;
        padding: 1.1rem 1.2rem;
        border: 1px solid var(--edupro-line);
        border-radius: 0.9rem;
        background: var(--edupro-surface);
        box-shadow: 0 4px 14px rgba(27, 55, 87, 0.045);
    }
    [data-testid="stMetricLabel"] {
        color: var(--edupro-muted);
        font-size: 0.82rem;
        font-weight: 600;
    }
    [data-testid="stMetricValue"] {
        color: var(--edupro-navy);
        font-weight: 700;
        letter-spacing: -0.035em;
    }
    [data-testid="stTabs"] [role="tablist"] {
        gap: 0.45rem;
        border-bottom: 1px solid var(--edupro-line);
    }
    [data-testid="stTabs"] button[role="tab"] {
        min-height: 3rem;
        padding: 0.65rem 1rem;
        border-radius: 0.65rem 0.65rem 0 0;
        color: var(--edupro-muted);
        font-weight: 600;
    }
    [data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
        color: var(--edupro-blue);
    }
    [data-testid="stTabs"] [data-baseweb="tab-highlight"] {
        background-color: var(--edupro-teal);
    }
    h2, h3 {color: var(--edupro-navy);}
    div[data-testid="stPlotlyChart"] {
        padding: 0.35rem;
        border: 1px solid rgba(228, 234, 242, 0.8);
        border-radius: 0.85rem;
        background: rgba(255,255,255,0.72);
    }
    div[data-testid="stDataFrame"] {
        overflow: hidden;
        border: 1px solid var(--edupro-line);
        border-radius: 0.75rem;
    }
    @media (max-width: 700px) {
        .block-container {padding-top: 1.1rem; padding-bottom: 2rem;}
        .edupro-hero {padding: 1.35rem 1.25rem;}
    }
    @media (prefers-reduced-motion: reduce) {
        *, *:before, *:after {scroll-behavior: auto !important; animation-duration: 0.01ms !important;}
    }
    </style>
    """,
    unsafe_allow_html=True,
)

px.defaults.template = "plotly_white"
px.defaults.color_discrete_sequence = [
    "#2563a6",
    "#0f9d91",
    "#e39b35",
    "#8063b8",
    "#d65b69",
]


@st.cache_data(show_spinner="Loading and validating the EduPro workbook...")
def get_data(path: str):
    return load_data(path)


st.markdown(
    """
    <div class="edupro-hero">
        <div class="edupro-eyebrow">EduPro · Learner intelligence</div>
        <h1>Learner Insights</h1>
        <p>Explore who is learning, what they enroll in, and how participation varies
        across learner groups. Enrollment represents a transaction event, including free courses.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

try:
    data = get_data(str(DATA_PATH))
except (FileNotFoundError, ValueError) as error:
    st.error(str(error))
    st.info(
        "Place the supplied workbook at "
        "`data/EduPro Online Platform.xlsx`, or set `EDUPRO_DATA_PATH` to its location."
    )
    st.stop()

all_users = data.users.copy()
all_enrollments = data.enrollments

age_options = sorted(
    all_users["Age"].map(age_group).unique(),
    key=lambda value: AGE_GROUP_ORDER.index(value),
)
gender_options = sorted(all_users["Gender"].unique().tolist())
category_options = sorted(all_enrollments["CourseCategory"].unique().tolist())
level_options = sorted(all_enrollments["CourseLevel"].unique().tolist())
available_dates = pd.to_datetime(
    all_enrollments["TransactionDate"], errors="coerce"
).dropna()

with st.sidebar:
    st.markdown("### Explore the data")
    st.caption("Use the filters to focus every view on selected learner and course groups.")
    selected_ages = st.multiselect("Learner age group", age_options, default=age_options)
    selected_genders = st.multiselect("Learner gender", gender_options, default=gender_options)
    selected_categories = st.multiselect(
        "Course category", category_options, default=category_options
    )
    selected_levels = st.multiselect("Course level", level_options, default=level_options)
    if available_dates.empty:
        selected_date_range = None
        st.caption("Date filtering is unavailable because the workbook has no valid dates.")
    else:
        earliest_date = available_dates.min().date()
        latest_date = available_dates.max().date()
        chosen_dates = st.date_input(
            "Transaction date range",
            value=(earliest_date, latest_date),
            min_value=earliest_date,
            max_value=latest_date,
        )
        if isinstance(chosen_dates, (tuple, list)):
            range_start = chosen_dates[0] if chosen_dates else earliest_date
            range_end = chosen_dates[1] if len(chosen_dates) > 1 else latest_date
        else:
            range_start = chosen_dates
            range_end = chosen_dates
        selected_date_range = (range_start, range_end)
    st.divider()
    st.caption(f"Source workbook  \n`{DATA_PATH.name}`")

filtered = filtered_enrollments(
    all_enrollments,
    age_groups=selected_ages,
    genders=selected_genders,
    categories=selected_categories,
    levels=selected_levels,
    date_range=selected_date_range,
)
demographic_users = all_users[
    all_users["Age"].map(age_group).isin(selected_ages)
    & all_users["Gender"].isin(selected_genders)
].copy()
demographic_users["AgeGroup"] = demographic_users["Age"].map(age_group)
demographic_users["AgeGroup"] = pd.Categorical(
    demographic_users["AgeGroup"], categories=AGE_GROUP_ORDER, ordered=True
)

activity = learner_activity(filtered)
enrollment_count = len(filtered)
registered_count = len(demographic_users)
female_learners = int(demographic_users["Gender"].eq("Female").sum())
gender_ratio = f"{female_learners / registered_count:.0%}" if registered_count else "N/A"

metric_columns = st.columns(4)
metric_columns[0].metric("Filtered enrollments", f"{enrollment_count:,}")
metric_columns[1].metric("Active learners", f"{activity['active_learners']:,}")
metric_columns[2].metric(
    "Courses per active learner", f"{activity['average_courses_per_learner']:.2f}"
)
metric_columns[3].metric("Female share of registered learners", gender_ratio)

with st.expander("Download filtered summary", expanded=False):
    st.caption(
        "Exports contain grouped enrollment counts only. Learner names, IDs, and "
        "transaction IDs are not included."
    )
    csv_export = enrollment_summary_csv(filtered)
    presentation_export = executive_summary_pptx(filtered, selected_date_range)
    csv_column, presentation_column = st.columns(2)
    csv_column.download_button(
        "Download aggregated CSV",
        data=csv_export,
        file_name="edupro_filtered_enrollment_summary.csv",
        mime="text/csv",
        disabled=filtered.empty,
        width="stretch",
    )
    presentation_column.download_button(
        "Download PowerPoint summary",
        data=presentation_export,
        file_name="edupro_filtered_summary.pptx",
        mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        disabled=filtered.empty,
        width="stretch",
    )

tab_overview, tab_demographics, tab_preferences, tab_quality = st.tabs(
    ["Overview", "Learner demographics", "Course preferences", "Data quality"]
)

with tab_overview:
    st.subheader("Enrollment at a glance")
    if filtered.empty:
        st.info("No enrollment records match these filters.")
    else:
        left, right = st.columns(2)
        age_counts = (
            filtered.groupby("AgeGroup", observed=False)
            .size()
            .reindex(AGE_GROUP_ORDER, fill_value=0)
            .rename_axis("Age group")
            .reset_index(name="Enrollments")
        )
        left.plotly_chart(
            px.bar(
                age_counts,
                x="Age group",
                y="Enrollments",
                title="Enrollments by learner age group",
                color="Enrollments",
                color_continuous_scale="Blues",
            ),
            width="stretch",
        )
        category_counts = (
            filtered.groupby("CourseCategory")
            .size()
            .sort_values()
            .rename_axis("Course category")
            .reset_index(name="Enrollments")
        )
        right.plotly_chart(
            px.bar(
                category_counts,
                x="Enrollments",
                y="Course category",
                orientation="h",
                title="Enrollment by course category",
                color="Enrollments",
                color_continuous_scale="Teal",
            ),
            width="stretch",
        )

        monthly = filtered.dropna(subset=["TransactionDate"]).copy()
        if not monthly.empty:
            monthly["Month"] = monthly["TransactionDate"].dt.to_period("M").astype(str)
            monthly_counts = (
                monthly.groupby("Month").size().rename("Enrollments").reset_index()
            )
            st.plotly_chart(
                px.line(
                    monthly_counts,
                    x="Month",
                    y="Enrollments",
                    markers=True,
                    title="Enrollment events over time",
                ),
                width="stretch",
            )
            st.caption(
                f"Selected transaction period: {selected_date_range[0]:%b %d, %Y} – "
                f"{selected_date_range[1]:%b %d, %Y}"
                if selected_date_range
                else "No valid transaction dates are available."
            )
        st.caption(
            "Charts use valid user-course matches. Age, gender, and date filters also apply "
            "to enrollment charts; category and level filters apply to enrollment charts only."
        )

with tab_demographics:
    st.subheader("Who is on the platform?")
    if demographic_users.empty:
        st.info("No registered learners match the selected age and gender filters.")
    else:
        left, right = st.columns(2)
        age_population = (
            demographic_users.groupby("AgeGroup", observed=False)
            .size()
            .reindex(AGE_GROUP_ORDER, fill_value=0)
            .rename_axis("Age group")
            .reset_index(name="Learners")
        )
        left.plotly_chart(
            px.bar(
                age_population,
                x="Age group",
                y="Learners",
                title="Registered learners by age group",
                color="Learners",
                color_continuous_scale="Blues",
            ),
            width="stretch",
        )
        gender_population = (
            demographic_users.groupby("Gender")
            .size()
            .sort_values(ascending=False)
            .rename_axis("Gender")
            .reset_index(name="Learners")
        )
        right.plotly_chart(
            px.bar(
                gender_population,
                x="Gender",
                y="Learners",
                title="Registered learner gender distribution",
                color="Gender",
                color_discrete_sequence=["#315a9a", "#18a999", "#e0a458", "#7d6bb3"],
            ),
            width="stretch",
        )

    st.markdown("#### Enrollment participation by age group")
    if filtered.empty:
        st.info("No enrollment records match these filters.")
    else:
        participation = (
            filtered.groupby("AgeGroup", observed=False)
            .agg(
                Enrollments=("TransactionID", "size"),
                ActiveLearners=("UserID", "nunique"),
            )
            .reindex(AGE_GROUP_ORDER, fill_value=0)
            .rename_axis("Age group")
            .reset_index()
        )
        participation["Courses per active learner"] = (
            participation["Enrollments"]
            .div(participation["ActiveLearners"].replace(0, pd.NA))
            .fillna(0)
            .round(2)
        )
        st.dataframe(participation, hide_index=True, width="stretch")

with tab_preferences:
    st.subheader("What learners enroll in")
    if filtered.empty:
        st.info("No enrollment records match these filters.")
    else:
        left, right = st.columns(2)
        age_category = pd.crosstab(filtered["AgeGroup"], filtered["CourseCategory"])
        age_category = age_category.reindex(
            [group for group in AGE_GROUP_ORDER if group in age_category.index]
        )
        left.plotly_chart(
            px.imshow(
                age_category,
                aspect="auto",
                text_auto=True,
                color_continuous_scale="Blues",
                labels={"x": "Course category", "y": "Age group", "color": "Enrollments"},
                title="Age group × course category",
            ),
            width="stretch",
        )
        level_gender = (
            filtered.groupby(["CourseLevel", "Gender"])
            .size()
            .rename("Enrollments")
            .reset_index()
        )
        right.plotly_chart(
            px.bar(
                level_gender,
                x="CourseLevel",
                y="Enrollments",
                color="Gender",
                barmode="group",
                title="Course level preference by gender",
                labels={"CourseLevel": "Course level"},
            ),
            width="stretch",
        )

        age_level_share = (
            pd.crosstab(
                filtered["AgeGroup"],
                filtered["CourseLevel"],
                normalize="index",
            )
            .mul(100)
            .reindex(
                [group for group in AGE_GROUP_ORDER if group in filtered["AgeGroup"].unique()]
            )
        )
        st.markdown("#### Course level mix by age group")
        st.plotly_chart(
            px.imshow(
                age_level_share,
                aspect="auto",
                text_auto=".1f",
                color_continuous_scale=["#e8f3f5", "#0f766e"],
                labels={
                    "x": "Course level",
                    "y": "Age group",
                    "color": "Share of age-group enrollments (%)",
                },
                title="Age group × course level (%)",
            ),
            width="stretch",
        )

        type_counts = (
            filtered.groupby("CourseType")
            .size()
            .sort_values(ascending=False)
            .rename_axis("Course type")
            .reset_index(name="Enrollments")
        )
        st.plotly_chart(
            px.bar(
                type_counts,
                x="Course type",
                y="Enrollments",
                title="Enrollment by course type",
                color="Course type",
            ),
            width="stretch",
        )
        concentration = activity["top_decile_enrollment_share_pct"]
        st.info(
            f"The busiest 10% of active learners account for {concentration:.1f}% "
            "of filtered enrollment events. The top-decile size is rounded up."
        )

with tab_quality:
    st.subheader("Workbook coverage and validation")
    quality_labels = {
        "users": "Registered learners",
        "courses": "Courses",
        "transactions": "Transaction rows",
        "valid_enrollments": "Valid user-course enrollment rows",
        "unmatched_user_transactions": "Transactions with an unknown user",
        "unmatched_course_transactions": "Transactions with an unknown course",
        "invalid_age_users": "Learners with a missing or invalid age",
        "invalid_transaction_dates": "Transactions with an invalid date",
        "invalid_amounts": "Transactions with a missing or invalid amount",
    }
    quality_table = pd.DataFrame(
        [{"Measure": quality_labels[key], "Rows": value} for key, value in data.quality.items()]
    )
    st.dataframe(quality_table, hide_index=True, width="stretch")
    st.caption(
        "Rows with an unmatched user or course are excluded from enrollment analyses. "
        "Missing dates do not remove an enrollment; they are omitted from the time chart. "
        "Missing age is represented as Unknown in population summaries."
    )
    st.caption(
        "Only fields needed for analysis are loaded. User names, email addresses, and "
        "teacher personal details are not included in the dashboard."
    )
