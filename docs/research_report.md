# Learner Demographics and Course Enrollment Behavior Analysis on EduPro

## Abstract

This descriptive study examines learner demographics and course enrollment behavior in the EduPro workbook. It joins the Users, Courses, and Transactions tables using their identifiers, validates the joins, and summarizes 3,000 learners and 10,000 valid enrollment events. Learners are nearly evenly split by gender, and the largest observed age band is 26–35. Data Science has the highest category enrollment count, although category counts are relatively close. Beginner and advanced course enrollments are also close in volume. The busiest 10% of learners account for 42.34% of enrollment events. All recorded learners are between 15 and 35 years old, so this dataset cannot describe participation among learners aged 36 and above.

## 1. Purpose and research questions

The analysis provides a descriptive baseline for course planning, learner engagement, and inclusive outreach. It addresses:

1. What is the age and gender distribution of learners in the workbook?
2. How do enrollments vary by age group and gender?
3. Which course categories, types, and levels have the most enrollment events?
4. How do course preferences differ across age and gender groups?
5. How concentrated are enrollment events among the most active learners?

This is not a prediction, causal analysis, learning-outcome evaluation, or monetization study.

## 2. Data and methodology

### 2.1 Sources and coverage

The workbook contains Users, Courses, Transactions, and Teachers sheets. The analysis uses the first three; teacher information is not needed to answer the learner-focused questions.

| Table | Rows used | Role |
|---|---:|---|
| Users | 3,000 | Learner ID, age, and gender |
| Courses | 60 | Course name, category, type, and level |
| Transactions | 10,000 | Learner-course events and dates |

Transaction dates range from 2025-01-01 to 2025-12-30. An enrollment event is one transaction row, including a free-course transaction. The workbook contains no repeated learner-course pairs.

### 2.2 Processing

1. Required columns and unique, nonblank primary keys are checked.
2. Transaction learner and course IDs are matched to the Users and Courses tables.
3. Valid transactions are joined to the demographic and course fields using many-to-one joins.
4. Only fields required for the analysis are retained. User names, email addresses, and teacher personal details are not loaded into the analysis table.
5. Ages are grouped into Under 18, 18–25, 26–35, 36–45, and 46+. The source brief's “36–45” and “45+” bands overlap at age 45; using 46+ avoids double counting.
6. Counts and within-group percentages are used to compare enrollment patterns. The top-decile activity measure sums enrollment events from the busiest 10% of learners, rounding the group size up.

The reusable analysis and validation code is in `analysis.py`; the interactive dashboard is in `app.py`.

### 2.3 Data quality

| Check | Result |
|---|---:|
| Transaction rows with a valid user and course | 10,000 / 10,000 |
| Transactions with an unknown user | 0 |
| Transactions with an unknown course | 0 |
| Learners with missing or invalid ages | 0 |
| Transactions with invalid dates | 0 |
| Transactions with missing or invalid amounts | 0 |
| Learners with at least one valid enrollment | 3,000 / 3,000 |

These checks establish referential completeness for the analyzed tables; they do not independently verify how the workbook was collected or whether it represents all EduPro learners.

## 3. Findings

### 3.1 Learner demographics and activity

| Age group | Learners | Share of learners | Enrollment events | Share of events |
|---|---:|---:|---:|---:|
| Under 18 | 433 | 14.43% | 1,469 | 14.69% |
| 18–25 | 1,121 | 37.37% | 3,732 | 37.32% |
| 26–35 | 1,446 | 48.20% | 4,799 | 47.99% |
| 36–45 | 0 | 0.00% | 0 | 0.00% |
| 46+ | 0 | 0.00% | 0 | 0.00% |
| **Total** | **3,000** | **100.00%** | **10,000** | **100.00%** |

The youngest learner is 15 and the oldest is 35. Thus, the observed Under 18 group comprises learners aged 15–17. The 26–35 band is the largest, representing about 48% of both learners and events. Enrollment shares are close to the corresponding learner shares across the observed age groups.

There are 1,520 female learners (50.67%) and 1,480 male learners (49.33%). Enrollment events are similarly distributed: 5,078 for female learners (50.78%) and 4,922 for male learners (49.22%).

All 3,000 learners have at least one valid enrollment. The average is 3.33 enrollment events per learner. The 300 learners with the most events (the top 10%) account for 42.34% of all events, indicating that activity is concentrated among a subset of learners. These are transaction counts, not measures of course completion or learning.

### 3.2 Course popularity

| Course category | Enrollment events | Share |
|---|---:|---:|
| Data Science | 916 | 9.16% |
| Finance | 864 | 8.64% |
| Web Development | 844 | 8.44% |
| Business | 833 | 8.33% |
| Project Management | 829 | 8.29% |
| Artificial Intelligence | 829 | 8.29% |
| Design | 827 | 8.27% |
| Cybersecurity | 819 | 8.19% |
| Machine Learning | 819 | 8.19% |
| Digital Marketing | 808 | 8.08% |
| Marketing | 806 | 8.06% |
| Programming | 806 | 8.06% |

Data Science has the highest count, but its share is 9.16%, compared with 8.06% for the two lowest categories. The category distribution is therefore broad rather than dominated by a single subject.

| Course type | Enrollment events | Share |
|---|---:|---:|
| Free | 6,403 | 64.03% |
| Paid | 3,597 | 35.97% |

| Course level | Enrollment events | Share |
|---|---:|---:|
| Beginner | 3,573 | 35.73% |
| Advanced | 3,475 | 34.75% |
| Intermediate | 2,952 | 29.52% |

Beginner and advanced event counts are close; beginner is ahead by 98 events. Intermediate accounts for about 30% of events. A count of enrollment events does not establish a learner's skill or proficiency.

### 3.3 Demographic preferences

Within each age group, the largest course category by event count is:

| Age group | Highest-count category | Events in that category | Share of the group's events |
|---|---|---:|---:|
| Under 18 | Finance | 136 | 9.26% |
| 18–25 | Data Science | 343 | 9.19% |
| 26–35 | Data Science | 459 | 9.56% |

No category takes more than 10% of any observed age group's events, so the top category in each group should not be interpreted as a strong exclusive preference.

The level mix by gender is also similar:

| Gender | Beginner | Intermediate | Advanced |
|---|---:|---:|---:|
| Female | 35.7% | 29.7% | 34.6% |
| Male | 35.8% | 29.3% | 34.9% |

Within the 18–25 and 26–35 groups, beginner events are each 36.0% of the group's events. Among Under 18 learners, advanced events are the largest level share (36.4%), followed by beginner (34.1%) and intermediate (29.5%). These are modest differences in observed enrollment mix, not evidence of different abilities or needs.

Free-course event shares range from 61.7% among Under 18 learners to 64.6% among 18–25 learners and 64.3% among 26–35 learners. The observed proportions are broadly similar.

## 4. Interpretation and recommendations

1. **Broaden age coverage before making platform-wide age claims.** The workbook contains no learners older than 35, so verify whether older learners are absent from this extract or absent from the source population before using it for age-inclusive planning.
2. **Maintain a broad subject portfolio.** Category enrollment is distributed fairly evenly. Data Science leads, but the small gap to other categories does not justify reducing breadth based on this workbook alone.
3. **Support multiple entry and progression points.** Beginner and advanced events are both common, while intermediate events are somewhat lower. Review course pathways and intermediate-level discoverability, then evaluate any changes with later enrollment and completion data.
4. **Use inclusive, not stereotyped, outreach.** Gender proportions and course-level mixes are close. The data does not support strong gender-specific course recommendations.
5. **Monitor engagement concentration.** The busiest 10% account for 42.34% of events. Track whether participation is broadening over time and whether less-active learners encounter barriers; this dataset alone cannot identify causes.
6. **Keep age-segment comparisons normalized.** Use within-group shares alongside raw counts, since age groups differ in size.

## 5. Limitations

- The analyzed age range is only 15–35. There are no observations for ages 36 and above.
- The workbook does not establish whether the records represent all EduPro learners, a sample, or a particular period of platform activity.
- A transaction is treated as an enrollment event. Completion, attendance, outcomes, learner goals, satisfaction, and unmet demand are not available.
- This is descriptive analysis. It does not establish causes, statistical significance, or future behavior.
- The workbook has gender values Female and Male for all 3,000 learners; the results cannot describe other gender identities.
- The workbook includes only a 2025 date range, so trends beyond that period cannot be inferred.

## 6. Conclusion

The workbook describes a balanced gender distribution, an observed learner base concentrated between ages 18 and 35, and broad category interest without a single overwhelmingly dominant subject. Beginner and advanced enrollment volumes are similar, while enrollment activity is concentrated among the busiest learners. These findings can guide questions for course and engagement planning, but a broader age sample and outcome measures are needed before drawing platform-wide conclusions about older learners, effectiveness, or unmet learner needs.

## Reproducibility

From the project directory, install dependencies, run `python -m pytest -q`, and launch `python -m streamlit run app.py`. The dashboard reads `data/EduPro Online Platform.xlsx` by default; `EDUPRO_DATA_PATH` can point to another workbook. The report's counts were calculated from the included workbook using the validation and join logic in `analysis.py`.
