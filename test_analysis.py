from datetime import date

import pandas as pd
import pytest

from analysis import age_group, filtered_enrollments, learner_activity, prepare_data


@pytest.mark.parametrize(
    ("age", "expected"),
    [
        (17, "Under 18"),
        (18, "18-25"),
        (25, "18-25"),
        (26, "26-35"),
        (35, "26-35"),
        (36, "36-45"),
        (45, "36-45"),
        (46, "46+"),
        (None, "Unknown"),
        (-1, "Unknown"),
    ],
)
def test_age_group_boundaries(age, expected):
    assert age_group(age) == expected


def test_prepare_data_joins_enrollments_and_excludes_unmatched_foreign_keys():
    users = pd.DataFrame(
        {
            "UserID": ["u1", "u2"],
            "UserName": ["private-name", "private-name-2"],
            "Email": ["private@example.com", "private2@example.com"],
            "Age": [17, 26],
            "Gender": ["Female", "Male"],
        }
    )
    courses = pd.DataFrame(
        {
            "CourseID": ["c1"],
            "CourseName": ["Intro"],
            "CourseCategory": ["Programming"],
            "CourseType": ["Free"],
            "CourseLevel": ["Beginner"],
        }
    )
    transactions = pd.DataFrame(
        {
            "TransactionID": ["t1", "t2", "t3"],
            "UserID": ["u1", "missing", "u2"],
            "CourseID": ["c1", "c1", "missing"],
            "TransactionDate": ["2025-01-01"] * 3,
            "Amount": [0, 0, 0],
        }
    )

    data = prepare_data(users, courses, transactions)

    assert len(data.enrollments) == 1
    assert data.enrollments.loc[0, "AgeGroup"] == "Under 18"
    assert data.quality["unmatched_user_transactions"] == 1
    assert data.quality["unmatched_course_transactions"] == 1
    assert "Email" not in data.enrollments.columns
    assert "UserName" not in data.enrollments.columns


def test_duplicate_primary_keys_fail_explicitly():
    users = pd.DataFrame(
        {"UserID": ["u1", "u1"], "Age": [20, 21], "Gender": ["Female", "Male"]}
    )
    courses = pd.DataFrame(
        {
            "CourseID": ["c1"],
            "CourseName": ["Intro"],
            "CourseCategory": ["Programming"],
            "CourseType": ["Free"],
            "CourseLevel": ["Beginner"],
        }
    )
    transactions = pd.DataFrame(
        {
            "TransactionID": ["t1"],
            "UserID": ["u1"],
            "CourseID": ["c1"],
            "TransactionDate": ["2025-01-01"],
            "Amount": [0],
        }
    )

    with pytest.raises(ValueError, match="duplicate IDs"):
        prepare_data(users, courses, transactions)


def test_invalid_ages_are_counted_in_data_quality():
    users = pd.DataFrame(
        {"UserID": ["u1", "u2", "u3"], "Age": [-1, 20.5, "invalid"], "Gender": ["Female"] * 3}
    )
    courses = pd.DataFrame(
        {
            "CourseID": ["c1"],
            "CourseName": ["Intro"],
            "CourseCategory": ["Programming"],
            "CourseType": ["Free"],
            "CourseLevel": ["Beginner"],
        }
    )
    transactions = pd.DataFrame(
        columns=["TransactionID", "UserID", "CourseID", "TransactionDate", "Amount"]
    )

    data = prepare_data(users, courses, transactions)

    assert data.quality["invalid_age_users"] == 3


def test_activity_summary_handles_empty_data_and_decile():
    empty = pd.DataFrame(columns=["UserID"])
    assert learner_activity(empty)["active_learners"] == 0

    enrollments = pd.DataFrame({"UserID": ["a", "a", "b", "c"]})
    summary = learner_activity(enrollments)
    assert summary["active_learners"] == 3
    assert summary["average_courses_per_learner"] == pytest.approx(4 / 3)
    assert summary["top_decile_enrollment_share_pct"] == pytest.approx(50)


def test_date_range_filter_includes_both_endpoints_and_excludes_invalid_dates():
    enrollments = pd.DataFrame(
        {
            "TransactionDate": ["2025-01-01", "2025-01-15", "2025-01-31", "invalid"],
            "AgeGroup": ["18-25"] * 4,
            "Gender": ["Female"] * 4,
            "CourseCategory": ["Design"] * 4,
            "CourseLevel": ["Beginner"] * 4,
        }
    )

    filtered = filtered_enrollments(
        enrollments,
        date_range=(date(2025, 1, 1), date(2025, 1, 31)),
    )

    assert len(filtered) == 3
