from datetime import date
from io import BytesIO, StringIO
import csv

import pandas as pd
from pptx import Presentation

from export_utils import enrollment_summary_csv, executive_summary_pptx


def _sample_enrollments():
    return pd.DataFrame(
        {
            "TransactionID": ["t1", "t2", "t3"],
            "UserID": ["u-private-1", "u-private-2", "u-private-1"],
            "TransactionDate": pd.to_datetime(
                ["2025-01-05", "2025-01-18", "2025-02-02"]
            ),
            "AgeGroup": ["18-25", "18-25", "26-35"],
            "Gender": ["Female", "Female", "Female"],
            "CourseCategory": ["Design", "Design", "Data Science"],
            "CourseType": ["Free", "Free", "Paid"],
            "CourseLevel": ["Beginner", "Beginner", "Advanced"],
        }
    )


def test_csv_export_is_monthly_aggregated_and_excludes_identifiers():
    csv_bytes = enrollment_summary_csv(_sample_enrollments())
    rows = list(csv.DictReader(StringIO(csv_bytes.decode("utf-8-sig"))))

    assert rows[0]["Month"] == "2025-01"
    assert rows[0]["Enrollments"] == "2"
    assert "UserID" not in rows[0]
    assert "TransactionID" not in rows[0]
    assert len(rows) == 2


def test_powerpoint_export_contains_aggregated_summary_slides_only():
    data = _sample_enrollments()
    pptx_bytes = executive_summary_pptx(
        data,
        (date(2025, 1, 1), date(2025, 2, 28)),
    )
    presentation = Presentation(BytesIO(pptx_bytes))
    slide_text = "\n".join(
        shape.text
        for slide in presentation.slides
        for shape in slide.shapes
        if shape.has_text_frame
    )

    assert len(presentation.slides) == 4
    assert "Learner Insights" in slide_text
    assert "Course level mix by age group" in slide_text
    assert "u-private-1" not in slide_text
