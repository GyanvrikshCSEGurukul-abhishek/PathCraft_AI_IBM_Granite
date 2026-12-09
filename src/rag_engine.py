import os
import pandas as pd
import streamlit as st

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")


@st.cache_data(show_spinner=False)
def load_datasets():
    """Loads the 3 structured CSV datasets for RAG retrieval and assessment.
    Cached so CSVs are read from disk only once per session."""
    courses_df = pd.read_csv(os.path.join(DATA_DIR, "courses_catalog.csv"))
    assess_df = pd.read_csv(os.path.join(DATA_DIR, "assessment_bank.csv"))
    roadmaps_df = pd.read_csv(os.path.join(DATA_DIR, "domain_roadmaps.csv"))
    return courses_df, assess_df, roadmaps_df


@st.cache_data(show_spinner=False)
def get_domains():
    courses_df, _, _ = load_datasets()
    return sorted(courses_df["domain"].unique().tolist())


def get_domain_questions(domain: str, limit: int = 5):
    """Fetches a balanced set of diagnostic questions (Beginner -> Advanced) for the selected domain."""
    _, assess_df, _ = load_datasets()
    sub = assess_df[assess_df["domain"] == domain].copy()
    if len(sub) <= limit:
        return sub.to_dict(orient="records")
    # Pick 2 Beginner, 2 Intermediate, 1 Advanced for balanced skill detection
    beg = sub[sub["difficulty"] == "Beginner"].head(2)
    inter = sub[sub["difficulty"] == "Intermediate"].head(2)
    adv = sub[sub["difficulty"] == "Advanced"].head(1)
    selected = pd.concat([beg, inter, adv]).head(limit)
    return selected.to_dict(orient="records")


def evaluate_skill_level(questions: list, user_answers: dict) -> tuple:
    """Calculates weighted score and determines student proficiency level."""
    total_weight = sum(q["difficulty_weight"] for q in questions)
    earned_weight = 0
    correct_count = 0

    for q in questions:
        qid = q["question_id"]
        if user_answers.get(qid) == q["correct_answer"]:
            earned_weight += q["difficulty_weight"]
            correct_count += 1

    pct = (earned_weight / total_weight * 100) if total_weight > 0 else 0
    if pct >= 75:
        level = "Advanced"
    elif pct >= 40:
        level = "Intermediate"
    else:
        level = "Beginner"

    return level, correct_count, len(questions), round(pct, 1)


@st.cache_data(show_spinner=False)
def retrieve_grounded_context(domain: str, level: str):
    """Retrieves matching courses and structured milestones from CSV datasets for RAG grounding."""
    courses_df, _, roadmaps_df = load_datasets()

    # Match domain courses prioritized by detected level + foundational prerequisites
    domain_courses = courses_df[courses_df["domain"] == domain].copy()
    level_order = {"Beginner": 1, "Intermediate": 2, "Advanced": 3}
    target_rank = level_order.get(level, 1)

    if target_rank == 1:
        filtered_courses = domain_courses[domain_courses["level"].isin(["Beginner", "Intermediate"])]
    elif target_rank == 2:
        filtered_courses = domain_courses[domain_courses["level"].isin(["Intermediate", "Advanced"])]
    else:
        filtered_courses = domain_courses[domain_courses["level"].isin(["Advanced", "Intermediate"])]

    # Fallback: if no courses matched the level filter, return all domain courses
    if filtered_courses.empty:
        filtered_courses = domain_courses

    # Retrieve domain milestones
    domain_milestones = roadmaps_df[
        (roadmaps_df["domain"] == domain) & (roadmaps_df["level"] == level)
    ].sort_values("week_number")

    # Also grab all domain milestones for broader context
    all_domain_milestones = roadmaps_df[roadmaps_df["domain"] == domain].sort_values(["level", "week_number"])

    return filtered_courses, domain_milestones, all_domain_milestones


def format_rag_context_text(courses_df: pd.DataFrame, milestones_df: pd.DataFrame) -> str:
    """Formats retrieved dataframe rows into clean context text for IBM Granite."""
    course_lines = []
    for _, r in courses_df.iterrows():
        course_lines.append(
            f"- [{r['course_id']}] {r['title']} | Level: {r['level']} | Duration: {r['duration_weeks']}w | "
            f"Platform: {r['platform']} | Skills: {r['skills_covered']} | URL: {r['url']}"
        )

    milestone_lines = []
    for _, m in milestones_df.iterrows():
        milestone_lines.append(
            f"- Week {m['week_number']} ({m['level']}): {m['module_title']} -> Objectives: {m['learning_objectives']} | "
            f"Mini-Project: {m['mini_project_task']} | Courses: {m['recommended_course_ids']}"
        )

    return (
        "VERIFIED COURSE CATALOG:\n" + "\n".join(course_lines) +
        "\n\nVERIFIED ROADMAP MILESTONES:\n" + "\n".join(milestone_lines)
    )
