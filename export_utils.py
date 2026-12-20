"""Privacy-minimized CSV and PowerPoint exports for the EduPro dashboard."""

from __future__ import annotations

from datetime import date
from io import BytesIO

import pandas as pd
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt

from analysis import AGE_GROUP_ORDER, learner_activity


_NAVY = RGBColor(20, 43, 74)
_BLUE = RGBColor(37, 99, 166)
_TEAL = RGBColor(15, 157, 145)
_INK = RGBColor(38, 54, 75)
_MUTED = RGBColor(100, 116, 139)
_PALE = RGBColor(241, 246, 251)
_WHITE = RGBColor(255, 255, 255)
_LEVEL_ORDER = ["Beginner", "Intermediate", "Advanced"]


def enrollment_summary_csv(enrollments: pd.DataFrame) -> bytes:
    """Create monthly grouped enrollment counts without learner identifiers."""
    dimensions = [
        "Month",
        "AgeGroup",
        "Gender",
        "CourseCategory",
        "CourseType",
        "CourseLevel",
    ]
    frame = enrollments.copy()
    dates = pd.to_datetime(frame["TransactionDate"], errors="coerce")
    frame["Month"] = dates.dt.to_period("M").astype("string")
    frame = frame.dropna(subset=["Month"])
    summary = (
        frame.groupby(dimensions, dropna=False, observed=True)
        .size()
        .rename("Enrollments")
        .reset_index()
        .sort_values(dimensions)
    )
    return summary.to_csv(index=False).encode("utf-8-sig")


def executive_summary_pptx(
    enrollments: pd.DataFrame,
    date_range: tuple[date, date] | None = None,
) -> bytes:
    """Build a compact presentation from aggregate enrollment results."""
    presentation = Presentation()
    presentation.slide_width = Inches(13.333)
    presentation.slide_height = Inches(7.5)
    blank_layout = presentation.slide_layouts[6]

    total = len(enrollments)
    learner_counts = enrollments.groupby("UserID").size()
    activity = learner_activity(enrollments)
    active_learners = int(learner_counts.size)
    average = total / active_learners if active_learners else 0.0
    date_label = (
        f"{date_range[0]:%b %d, %Y} – {date_range[1]:%b %d, %Y}"
        if date_range
        else "All available dates"
    )

    cover = presentation.slides.add_slide(blank_layout)
    _set_background(cover, _NAVY)
    _add_shape(cover, MSO_SHAPE.RECTANGLE, 0, 0, 0.18, 7.5, _TEAL)
    _add_text(cover, "EDUPRO  /  LEARNER INTELLIGENCE", 0.85, 1.15, 10.8, 0.4, 12, _TEAL, True)
    _add_text(
        cover,
        "Learner Insights",
        0.85,
        1.85,
        11.3,
        0.9,
        36,
        _WHITE,
        True,
    )
    _add_text(
        cover,
        "Learner demographics and course enrollment behavior",
        0.9,
        2.95,
        10.8,
        0.55,
        19,
        _WHITE,
    )
    _add_shape(cover, MSO_SHAPE.ROUNDED_RECTANGLE, 0.9, 4.65, 5.3, 0.75, _BLUE)
    _add_text(cover, f"Selected period  ·  {date_label}", 1.15, 4.85, 4.9, 0.3, 13, _WHITE, True)
    _add_text(
        cover,
        "Aggregated dashboard export. No learner IDs or personal details are included.",
        0.9,
        6.65,
        11.6,
        0.35,
        11,
        RGBColor(205, 220, 235),
    )

    snapshot = presentation.slides.add_slide(blank_layout)
    _set_background(snapshot, _WHITE)
    _add_title(snapshot, "Engagement snapshot")
    metrics = [
        ("Enrollment events", f"{total:,}"),
        ("Active learners", f"{active_learners:,}"),
        ("Events per learner", f"{average:.2f}"),
        ("Top 10% share", f"{activity['top_decile_enrollment_share_pct']:.1f}%"),
    ]
    for index, (label, value) in enumerate(metrics):
        x = 0.75 + index * 3.12
        _add_shape(snapshot, MSO_SHAPE.ROUNDED_RECTANGLE, x, 1.65, 2.8, 1.35, _PALE)
        _add_text(snapshot, label, x + 0.18, 1.9, 2.45, 0.3, 11, _MUTED, True)
        _add_text(snapshot, value, x + 0.18, 2.25, 2.45, 0.5, 23, _NAVY, True)
    gender_counts = enrollments["Gender"].value_counts()
    gender_lines = [
        f"{gender}: {count:,} events ({count / total:.1%})"
        for gender, count in gender_counts.items()
    ] if total else ["No enrollment events in the selected filters."]
    _add_text(snapshot, "Enrollment events by gender", 0.85, 3.55, 5.3, 0.35, 16, _NAVY, True)
    _add_text(snapshot, "\n".join(gender_lines), 0.9, 4.05, 5.3, 1.4, 14, _INK)
    _add_text(
        snapshot,
        "Enrollment is counted from transaction rows; it does not indicate course completion.",
        0.85,
        6.65,
        11.6,
        0.35,
        11,
        _MUTED,
    )

    profile = presentation.slides.add_slide(blank_layout)
    _set_background(profile, _WHITE)
    _add_title(profile, "Learner and course profile")
    age_counts = enrollments["AgeGroup"].value_counts()
    category_counts = enrollments["CourseCategory"].value_counts().head(6)
    level_counts = enrollments["CourseLevel"].value_counts()
    _add_text(profile, "Enrollment events by age group", 0.85, 1.45, 3.7, 0.4, 15, _NAVY, True)
    _add_text(
        profile,
        _formatted_counts(age_counts, total, AGE_GROUP_ORDER),
        0.9,
        1.95,
        3.55,
        3.9,
        12,
        _INK,
    )
    _add_text(profile, "Most enrolled categories", 4.7, 1.45, 3.7, 0.4, 15, _NAVY, True)
    _add_text(
        profile,
        _formatted_counts(category_counts, total),
        4.75,
        1.95,
        3.55,
        3.9,
        12,
        _INK,
    )
    _add_text(profile, "Enrollment events by course level", 8.55, 1.45, 3.9, 0.4, 15, _NAVY, True)
    _add_text(
        profile,
        _formatted_counts(level_counts, total, _LEVEL_ORDER),
        8.6,
        1.95,
        3.65,
        3.9,
        12,
        _INK,
    )
    _add_footer(profile)

    level_by_age = presentation.slides.add_slide(blank_layout)
    _set_background(level_by_age, _WHITE)
    _add_title(level_by_age, "Course level mix by age group")
    if total:
        level_share = pd.crosstab(
            enrollments["AgeGroup"],
            enrollments["CourseLevel"],
            normalize="index",
        ).mul(100)
        level_share = level_share.reindex(
            [group for group in AGE_GROUP_ORDER if group in level_share.index]
        )
        level_names = [level for level in _LEVEL_ORDER if level in level_share.columns]
        header = "Age group".ljust(18) + "".join(f"{level:>18}" for level in level_names)
        rows = [header, "-" * len(header)]
        for age, values in level_share.iterrows():
            rows.append(
                f"{age:<18}"
                + "".join(f"{values.get(level, 0):>17.1f}%" for level in level_names)
            )
        table_text = "\n".join(rows)
    else:
        table_text = "No enrollment events in the selected filters."
    _add_shape(level_by_age, MSO_SHAPE.ROUNDED_RECTANGLE, 0.8, 1.65, 11.75, 2.7, _PALE)
    _add_text(level_by_age, table_text, 1.1, 2.0, 11.1, 2.0, 15, _INK)
    _add_text(
        level_by_age,
        "Percentages are calculated within each age group. They describe enrollment mix, "
        "not learner ability or course completion.",
        0.9,
        5.0,
        11.5,
        0.75,
        13,
        _MUTED,
    )
    _add_footer(level_by_age)

    output = BytesIO()
    presentation.save(output)
    return output.getvalue()


def _formatted_counts(
    counts: pd.Series,
    total: int,
    order: list[str] | None = None,
) -> str:
    labels = order if order is not None else counts.index.tolist()
    lines = []
    for label in labels:
        count = int(counts.get(label, 0))
        if count:
            share = count / total * 100 if total else 0.0
            lines.append(f"- {label}: {count:,} ({share:.1f}%)")
    return "\n".join(lines) if lines else "No enrollment events."


def _set_background(slide, color: RGBColor) -> None:
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color


def _add_title(slide, title: str) -> None:
    _add_shape(slide, MSO_SHAPE.RECTANGLE, 0, 0, 13.333, 0.12, _TEAL)
    _add_text(slide, title, 0.8, 0.55, 11.7, 0.65, 25, _NAVY, True)


def _add_footer(slide) -> None:
    _add_text(
        slide,
        "Aggregated dashboard export  ·  No learner identifiers included",
        0.85,
        6.85,
        11.6,
        0.25,
        10,
        _MUTED,
    )


def _add_shape(slide, shape_type, x, y, width, height, fill: RGBColor) -> None:
    shape = slide.shapes.add_shape(
        shape_type,
        Inches(x),
        Inches(y),
        Inches(width),
        Inches(height),
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.fill.background()


def _add_text(
    slide,
    text: str,
    x: float,
    y: float,
    width: float,
    height: float,
    size: int,
    color: RGBColor,
    bold: bool = False,
) -> None:
    textbox = slide.shapes.add_textbox(
        Inches(x),
        Inches(y),
        Inches(width),
        Inches(height),
    )
    text_frame = textbox.text_frame
    text_frame.word_wrap = True
    text_frame.margin_left = Inches(0.02)
    text_frame.margin_right = Inches(0.02)
    text_frame.margin_top = Inches(0.02)
    text_frame.margin_bottom = Inches(0.02)
    paragraph = text_frame.paragraphs[0]
    paragraph.text = text
    paragraph.font.name = "Aptos"
    paragraph.font.size = Pt(size)
    paragraph.font.bold = bold
    paragraph.font.color.rgb = color
