"""Data loading, validation, and descriptive analysis for EduPro."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from math import ceil
from pathlib import Path
from typing import Any

import pandas as pd


REQUIRED_COLUMNS = {
    "Users": {"UserID", "Age", "Gender"},
    "Courses": {
        "CourseID",
        "CourseName",
        "CourseCategory",
        "CourseType",
        "CourseLevel",
    },
    "Transactions": {
        "TransactionID",
        "UserID",
        "CourseID",
        "TransactionDate",
        "Amount",
    },
}

AGE_GROUP_ORDER = ["Under 18", "18-25", "26-35", "36-45", "46+", "Unknown"]


@dataclass
class EduProData:
    users: pd.DataFrame
    courses: pd.DataFrame
    transactions: pd.DataFrame
    enrollments: pd.DataFrame
    quality: dict[str, int]


def age_group(age: Any) -> str:
    """Return a non-overlapping age band, including a label for missing ages."""
    if pd.isna(age):
        return "Unknown"
    try:
        value = float(age)
    except (TypeError, ValueError):
        return "Unknown"
    if not value.is_integer() or value < 0:
        return "Unknown"
    if value < 18:
        return "Under 18"
    if value <= 25:
        return "18-25"
    if value <= 35:
        return "26-35"
    if value <= 45:
        return "36-45"
    return "46+"


def _clean_frame(frame: pd.DataFrame) -> pd.DataFrame:
    result = frame.copy()
    result.columns = [str(column).strip() for column in result.columns]
    return result


def _require_columns(name: str, frame: pd.DataFrame) -> None:
    missing = REQUIRED_COLUMNS[name].difference(frame.columns)
    if missing:
        raise ValueError(f"{name} sheet is missing required columns: {', '.join(sorted(missing))}")


def _normalize_id(frame: pd.DataFrame, column: str, sheet_name: str) -> None:
    frame[column] = frame[column].astype("string").str.strip()
    if frame[column].isna().any() or frame[column].eq("").any():
        raise ValueError(f"{sheet_name}.{column} contains blank IDs.")
    if frame[column].duplicated().any():
        raise ValueError(f"{sheet_name}.{column} contains duplicate IDs.")


def prepare_data(
    users: pd.DataFrame,
    courses: pd.DataFrame,
    transactions: pd.DataFrame,
) -> EduProData:
    """Validate workbook tables and create a privacy-minimized enrollment table."""
    users = _clean_frame(users)
    courses = _clean_frame(courses)
    transactions = _clean_frame(transactions)
    for name, frame in (
        ("Users", users),
        ("Courses", courses),
        ("Transactions", transactions),
    ):
        _require_columns(name, frame)

    users = users[["UserID", "Age", "Gender"]].copy()
    courses = courses[
        ["CourseID", "CourseName", "CourseCategory", "CourseType", "CourseLevel"]
    ].copy()
    transactions = transactions[
        ["TransactionID", "UserID", "CourseID", "TransactionDate", "Amount"]
    ].copy()

    _normalize_id(users, "UserID", "Users")
    _normalize_id(courses, "CourseID", "Courses")
    _normalize_id(transactions, "TransactionID", "Transactions")
    for frame, column in (
        (transactions, "UserID"),
        (transactions, "CourseID"),
    ):
        frame[column] = frame[column].astype("string").str.strip()

    users["Age"] = pd.to_numeric(users["Age"], errors="coerce")
    users["Gender"] = users["Gender"].astype("string").str.strip().fillna("Unknown")
    users.loc[users["Gender"].eq(""), "Gender"] = "Unknown"
    for column in ("CourseName", "CourseCategory", "CourseType", "CourseLevel"):
        courses[column] = courses[column].astype("string").str.strip().fillna("Unknown")
        courses.loc[courses[column].eq(""), column] = "Unknown"
    transactions["TransactionDate"] = pd.to_datetime(
        transactions["TransactionDate"], errors="coerce"
    )
    transactions["Amount"] = pd.to_numeric(transactions["Amount"], errors="coerce")

    unmatched_users = ~transactions["UserID"].isin(users["UserID"])
    unmatched_courses = ~transactions["CourseID"].isin(courses["CourseID"])
    valid_transactions = transactions.loc[~(unmatched_users | unmatched_courses)].copy()

    enrollments = (
        valid_transactions.merge(users, on="UserID", how="inner", validate="many_to_one")
        .merge(courses, on="CourseID", how="inner", validate="many_to_one")
    )
    enrollments["AgeGroup"] = enrollments["Age"].map(age_group)
    enrollments["Gender"] = enrollments["Gender"].fillna("Unknown")
    enrollments["CourseCategory"] = enrollments["CourseCategory"].fillna("Unknown")
    enrollments["CourseType"] = enrollments["CourseType"].fillna("Unknown")
    enrollments["CourseLevel"] = enrollments["CourseLevel"].fillna("Unknown")

    quality = {
        "users": len(users),
        "courses": len(courses),
        "transactions": len(transactions),
        "valid_enrollments": len(enrollments),
        "unmatched_user_transactions": int(unmatched_users.sum()),
        "unmatched_course_transactions": int(unmatched_courses.sum()),
        "invalid_age_users": int(users["Age"].map(age_group).eq("Unknown").sum()),
        "invalid_transaction_dates": int(transactions["TransactionDate"].isna().sum()),
        "invalid_amounts": int(transactions["Amount"].isna().sum()),
    }
    return EduProData(users, courses, transactions, enrollments, quality)


def load_data(workbook_path: str | Path) -> EduProData:
    """Load the required sheets from the EduPro Excel workbook."""
    path = Path(workbook_path)
    if not path.is_file():
        raise FileNotFoundError(f"Dataset not found: {path}")

    workbook = pd.ExcelFile(path)
    required_sheets = set(REQUIRED_COLUMNS)
    missing_sheets = required_sheets.difference(workbook.sheet_names)
    if missing_sheets:
        raise ValueError(
            f"Workbook is missing required sheets: {', '.join(sorted(missing_sheets))}"
        )
    return prepare_data(
        pd.read_excel(workbook, sheet_name="Users"),
        pd.read_excel(workbook, sheet_name="Courses"),
        pd.read_excel(workbook, sheet_name="Transactions"),
    )


def filtered_enrollments(
    enrollments: pd.DataFrame,
    age_groups: list[str] | None = None,
    genders: list[str] | None = None,
    categories: list[str] | None = None,
    levels: list[str] | None = None,
    date_range: tuple[date, date] | None = None,
) -> pd.DataFrame:
    """Filter enrollment events; None means no restriction for that dimension."""
    result = enrollments
    for column, selected in (
        ("AgeGroup", age_groups),
        ("Gender", genders),
        ("CourseCategory", categories),
        ("CourseLevel", levels),
    ):
        if selected is not None:
            result = result[result[column].isin(selected)]
    if date_range is not None:
        start_date, end_date = date_range
        dates = pd.to_datetime(result["TransactionDate"], errors="coerce").dt.date
        result = result[dates.ge(start_date) & dates.le(end_date)]
    return result.copy()


def learner_activity(enrollments: pd.DataFrame) -> dict[str, float | int]:
    """Summarize activity and the share of enrollments from the busiest decile."""
    counts = enrollments.groupby("UserID").size().sort_values(ascending=False)
    if counts.empty:
        return {
            "active_learners": 0,
            "average_courses_per_learner": 0.0,
            "top_decile_enrollment_share_pct": 0.0,
        }
    top_decile_count = max(1, ceil(len(counts) * 0.10))
    return {
        "active_learners": int(len(counts)),
        "average_courses_per_learner": float(counts.mean()),
        "top_decile_enrollment_share_pct": float(
            counts.iloc[:top_decile_count].sum() / counts.sum() * 100
        ),
    }
