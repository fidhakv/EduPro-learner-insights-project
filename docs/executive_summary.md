# EduPro Learner Insights — Executive Summary

## Purpose

This analysis describes who appears in the supplied EduPro workbook and how they enroll in courses. It is intended to support course planning, engagement discussions, and inclusive outreach. It does not predict behavior or assess learning outcomes.

## At a glance

- **3,000 learners**, **60 courses**, and **10,000 valid enrollment events** are included.
- All 3,000 learners have at least one enrollment event; the average is **3.33 events per learner**.
- The learner population is **50.67% female** and **49.33% male**. Enrollment events are similarly split: **50.78% female learners** and **49.22% male learners**.
- **26–35** is the largest observed age group (1,446 learners; 48.20%), followed by **18–25** (1,121; 37.37%) and **Under 18** (433; 14.43%).
- **Data Science** has the highest category count at 916 events (9.16%). The category spread is modest: Marketing and Programming are lowest at 806 each (8.06%).
- Enrollment level mix is **35.73% Beginner**, **34.75% Advanced**, and **29.52% Intermediate**.
- The busiest 10% of learners account for **42.34%** of enrollment events.
- All transaction rows matched a learner and course; the workbook has no invalid ages or dates in the analyzed records.

## What this suggests

1. Learners in the available records enroll across a broad range of course subjects; the category data does not indicate a single dominant area.
2. Beginner and advanced courses both attract substantial enrollment. Review the discoverability and sequencing of intermediate courses, while checking completion data before making changes.
3. Gender differences in both learner counts and course-level mix are small in this dataset. Current evidence favors broadly inclusive programming over strong gender-based assumptions.
4. Enrollment activity is concentrated among a subset of learners. Monitor participation over time and explore barriers for less-active learners before attributing causes.
5. The observed age-group enrollment shares closely match their shares of the learner population. Use within-group rates as well as counts when comparing cohorts.

## Critical limitation

The youngest learner is 15 and the oldest is 35. There are no records for learners aged 36 or older. The dataset therefore cannot answer how older adults use EduPro or support conclusions about age representation across the full adult population. Confirm the scope of the source extract and expand age coverage before using these findings for platform-wide age planning.

## Recommended next steps

- Confirm whether the workbook is a complete platform extract and whether learners aged 36+ are represented elsewhere.
- Continue offering a broad category portfolio; evaluate course pathways and intermediate-level visibility using subsequent enrollment and completion measures.
- Track the same demographic and course indicators over additional periods, and add completion, learner goals, and feedback if those outcomes are in scope.
- Keep recommendations descriptive and avoid inferring ability, satisfaction, or causal preferences from enrollment counts alone.

## Dashboard

Run `python -m streamlit run app.py` from the project directory. The dashboard provides filters for age group, gender, course category, and course level, plus views for demographics, preferences, enrollment over time, and data quality. See [the full research report](research_report.md) for methods, detailed results, and limitations.
