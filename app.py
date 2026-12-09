import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
from src.ibm_client import get_ibm_config, generate_granite_response
from src.rag_engine import (
    load_datasets,
    get_domains,
    get_domain_questions,
    evaluate_skill_level,
    retrieve_grounded_context,
    format_rag_context_text,
)

# Page Configuration
st.set_page_config(
    page_title="PathCraft AI | IBM Granite Course Pathway Agent",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom Modern Responsive CSS (Hides Deploy button + Adds Sidebar Hover Effects)
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    .stDeployButton, [data-testid="stDeployButton"], [data-testid="stAppDeployButton"] {
        display: none !important;
        visibility: hidden !important;
    }
    /* Sidebar Input Boxes & Dropdown Hover Effect */
    [data-testid="stSidebar"] input:hover,
    [data-testid="stSidebar"] [data-baseweb="select"] > div:hover {
        border-color: #0284c7 !important;
        box-shadow: 0 0 0 3px rgba(2, 132, 199, 0.16) !important;
        transition: all 0.2s ease !important;
    }
    /* Sidebar Slider Thumb Hover Effect */
    [data-testid="stSidebar"] [role="slider"]:hover {
        transform: scale(1.18);
        box-shadow: 0 0 0 5px rgba(2, 132, 199, 0.25) !important;
        transition: all 0.2s ease !important;
    }
    /* Sidebar Save & Reset Buttons Hover Lift */
    [data-testid="stSidebar"] .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(2, 132, 199, 0.28) !important;
        border-color: #0284c7 !important;
    }
    .hero-banner {
        background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 55%, #0284c7 100%);
        padding: 2rem 2.2rem;
        border-radius: 16px;
        color: #ffffff;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 25px rgba(15, 23, 42, 0.18);
    }
    .hero-banner h1 {
        margin: 0;
        font-size: 2rem;
        font-weight: 700;
        letter-spacing: -0.02em;
    }
    .hero-banner p {
        margin: 0.5rem 0 0 0;
        font-size: 1rem;
        color: #e0f2fe;
    }
    .badge-ibm {
        display: inline-block;
        background: rgba(255, 255, 255, 0.16);
        border: 1px solid rgba(255, 255, 255, 0.3);
        padding: 0.25rem 0.75rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        margin-bottom: 0.75rem;
    }
    .metric-card {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 1rem 1.2rem;
        text-align: center;
    }
    .metric-card h3 {
        margin: 0;
        font-size: 1.4rem;
        color: #0f172a;
    }
    .metric-card p {
        margin: 0.25rem 0 0 0;
        font-size: 0.85rem;
        color: #64748b;
    }
    .milestone-card {
        background: #ffffff;
        border-left: 5px solid #0284c7;
        border-top: 1px solid #e2e8f0;
        border-right: 1px solid #e2e8f0;
        border-bottom: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 1rem 1.25rem;
        margin-bottom: 0.9rem;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
    }
    .stButton > button {
        border-radius: 10px;
        font-weight: 600;
        transition: all 0.2s ease;
    }
    @media (max-width: 768px) {
        .hero-banner { padding: 1.3rem; }
        .hero-banner h1 { font-size: 1.45rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Initialize Session State & Persistent Profile Values
if "reset_counter" not in st.session_state:
    st.session_state.reset_counter = 0
if "saved_name" not in st.session_state:
    st.session_state.saved_name = ""
if "saved_domain_idx" not in st.session_state:
    st.session_state.saved_domain_idx = 0
if "saved_hours" not in st.session_state:
    st.session_state.saved_hours = 2
if "saved_goal" not in st.session_state:
    st.session_state.saved_goal = ""
if "assessed_level" not in st.session_state:
    st.session_state.assessed_level = None
if "assessment_stats" not in st.session_state:
    st.session_state.assessment_stats = None
if "ai_roadmap" not in st.session_state:
    st.session_state.ai_roadmap = ""
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "completed_milestones" not in st.session_state:
    st.session_state.completed_milestones = set()
if "profile_submitted" not in st.session_state:
    st.session_state.profile_submitted = False
if "collapse_sidebar_tick" not in st.session_state:
    st.session_state.collapse_sidebar_tick = 0
# Store domain/hours at roadmap-generation time so Tab 2 metrics reflect the generated plan
if "roadmap_domain" not in st.session_state:
    st.session_state.roadmap_domain = ""
if "roadmap_hours" not in st.session_state:
    st.session_state.roadmap_hours = 2

# Sidebar — Student Profile & IBM watsonx.ai Status
ibm_cfg = get_ibm_config()
domains = get_domains()
rc = st.session_state.reset_counter

with st.sidebar:
    st.markdown("### 🎓 Student Profile")
    student_name = st.text_input(
        "Your Name",
        value=st.session_state.saved_name,
        placeholder="Enter your name",
        key=f"name_{rc}",
    )
    selected_domain = st.selectbox(
        "Target Career Domain",
        domains,
        index=st.session_state.saved_domain_idx,
        key=f"domain_{rc}",
    )
    daily_hours = st.slider(
        "Daily Study Hours",
        min_value=1,
        max_value=6,
        value=st.session_state.saved_hours,
        key=f"hours_{rc}",
    )
    target_goal = st.text_input(
        "Career / Project Goal",
        value=st.session_state.saved_goal,
        placeholder="e.g., Build portfolio projects & crack internships",
        key=f"goal_{rc}",
    )

    # Keep profile values saved in session_state until Reset is clicked
    st.session_state.saved_name = student_name
    st.session_state.saved_domain_idx = domains.index(selected_domain)
    st.session_state.saved_hours = daily_hours
    st.session_state.saved_goal = target_goal

    # Show Save / Reset buttons once user enters profile details
    has_entered_details = bool(student_name.strip() or target_goal.strip())
    if has_entered_details:
        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            if st.button("✅ Save Profile", type="primary", use_container_width=True):
                st.session_state.profile_submitted = True
                st.session_state.collapse_sidebar_tick += 1
                st.rerun()
        with col_btn2:
            if st.button("🔄 Reset All", use_container_width=True):
                st.session_state.saved_name = ""
                st.session_state.saved_domain_idx = 0
                st.session_state.saved_hours = 2
                st.session_state.saved_goal = ""
                st.session_state.assessed_level = None
                st.session_state.assessment_stats = None
                st.session_state.ai_roadmap = ""
                st.session_state.chat_history = []
                st.session_state.completed_milestones = set()
                st.session_state.profile_submitted = False
                st.session_state.collapse_sidebar_tick += 1
                st.session_state.reset_counter += 1
                st.rerun()

    if st.session_state.profile_submitted and st.session_state.saved_name.strip():
        st.success(f"Active Student: **{st.session_state.saved_name.strip()}**")

    st.divider()
    st.markdown("### 🔌 IBM watsonx.ai Status")
    if ibm_cfg["is_configured"]:
        st.success(f"Connected: `{ibm_cfg['model_id']}`")
        st.caption(f"Endpoint: `{ibm_cfg['url']}`")
    else:
        st.warning("API Key Not Set in `.env`")
        st.caption("Please paste your `WATSONX_API_KEY` and `WATSONX_PROJECT_ID` in the `.env` file inside the root folder.")

    st.divider()
    st.caption("AICTE-2026 | IBM SkillsBuild Agentic AI (PS No. 12)")

# Reliable Auto-Collapse Sidebar Script (runs with unique tick key & retry loop)
if st.session_state.collapse_sidebar_tick > 0:
    tick = st.session_state.collapse_sidebar_tick
    components.html(
        f"""
        <!-- tick:{tick} -->
        <script>
        (function() {{
            const parentWin = window.parent;
            const doc = parentWin.document;
            const storageKey = "pathcraft_sidebar_closed_tick";
            if (parentWin.sessionStorage.getItem(storageKey) === "{tick}") return;

            let attempts = 0;
            const timer = setInterval(() => {{
                attempts++;
                const sidebar = doc.querySelector('[data-testid="stSidebar"]');
                if (!sidebar) {{
                    if (attempts > 25) clearInterval(timer);
                    return;
                }}
                const isExpanded = sidebar.getAttribute('aria-expanded') === 'true' || sidebar.offsetWidth > 80;
                if (isExpanded) {{
                    const btn =
                        doc.querySelector('[data-testid="stSidebarCollapseButton"] button') ||
                        doc.querySelector('[data-testid="stSidebarHeader"] button') ||
                        doc.querySelector('[data-testid="collapsedControl"] button') ||
                        sidebar.querySelector('button[aria-label*="Close"]') ||
                        sidebar.querySelector('button[aria-label*="Collapse"]') ||
                        sidebar.querySelector('button');
                    if (btn) {{
                        btn.click();
                        parentWin.sessionStorage.setItem(storageKey, "{tick}");
                        clearInterval(timer);
                    }}
                }} else {{
                    parentWin.sessionStorage.setItem(storageKey, "{tick}");
                    clearInterval(timer);
                }}
                if (attempts > 25) clearInterval(timer);
            }}, 100);
        }})();
        </script>
        """,
        height=0,
        width=0,
    )

# Active display values remembered across reruns until Reset All is clicked
active_student_name = st.session_state.saved_name.strip() or "Future Innovator"
active_target_goal = st.session_state.saved_goal.strip() or "Build portfolio projects & crack internship interviews"

# Hero Header
welcome_line = f"Welcome, <b>{st.session_state.saved_name.strip()}</b>! " if st.session_state.saved_name.strip() else ""
st.markdown(
    f"""
    <div class="hero-banner">
        <span class="badge-ibm">IBM watsonx.ai • IBM Granite Powered • RAG Agentic AI</span>
        <h1>PathCraft AI — Personalized Course Pathway Coach</h1>
        <p>{welcome_line}Assess your current skills, generate a verified week-by-week learning roadmap, and dynamically adapt your study plan.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Navigation Tabs
tab1, tab2, tab3, tab4 = st.tabs(
    [
        "1️⃣ Skill Assessment",
        "2️⃣ Personalized Roadmap",
        "3️⃣ Adaptive AI Mentor",
        "4️⃣ Course Catalog Explorer",
    ]
)

# ==============================================================================
# TAB 1: DIAGNOSTIC SKILL ASSESSMENT
# ==============================================================================
with tab1:
    st.subheader(f"Diagnostic Skill Check: {selected_domain}")
    st.write("Answer the 5 quick questions below to evaluate your current skill level:")

    questions = get_domain_questions(selected_domain, limit=5)
    user_answers = {}

    with st.form(f"skill_assessment_form_{rc}"):
        for idx, q in enumerate(questions, start=1):
            st.markdown(f"**Q{idx}. [{q['difficulty']}] {q['question']}**")
            options = [q["option_a"], q["option_b"], q["option_c"], q["option_d"]]
            user_answers[q["question_id"]] = st.radio(
                label=f"Select answer for Q{idx}",
                options=options,
                key=f"radio_{q['question_id']}_{rc}",
                label_visibility="collapsed",
            )
            st.write("")

        submitted = st.form_submit_button("🚀 Evaluate Skills & Generate AI Roadmap", type="primary", use_container_width=True)

    if submitted:
        level, correct, total, pct = evaluate_skill_level(questions, user_answers)
        st.session_state.assessed_level = level
        st.session_state.assessment_stats = (correct, total, pct)

        courses_sub, milestones_sub, _ = retrieve_grounded_context(selected_domain, level)
        rag_context = format_rag_context_text(courses_sub, milestones_sub)

        # Snapshot domain and hours at generation time for accurate Tab 2 metrics
        st.session_state.roadmap_domain = selected_domain
        st.session_state.roadmap_hours = daily_hours

        sys_prompt = (
            "You are PathCraft AI, an expert Agentic AI Career & Course Pathway Coach powered by IBM Granite. "
            "Use ONLY the provided verified course catalog and roadmap milestones to build a realistic, encouraging, "
            "week-by-week personalized learning pathway in clear, beginner-friendly English. "
            "Refer to courses by their full Course Title and Platform (do NOT output internal database codes like CRS-101 or RM-501)."
        )
        usr_prompt = (
            f"Student Name: {active_student_name}\n"
            f"Target Domain: {selected_domain}\n"
            f"Assessed Skill Level: {level} (Quiz Score: {correct}/{total}, {pct}%)\n"
            f"Daily Study Time: {daily_hours} hours/day\n"
            f"Career Goal: {active_target_goal}\n\n"
            f"RETRIEVED KNOWLEDGE BASE:\n{rag_context}\n\n"
            "Generate a structured 4-to-6 week personalized study roadmap with weekly focus, recommended courses (using full Course Title & Platform only, no CRS codes), "
            "and hands-on mini-projects tailored to their daily study hours."
        )

        with st.spinner("IBM Granite is analyzing your assessment and crafting your personalized roadmap..."):
            st.session_state.ai_roadmap = generate_granite_response(sys_prompt, usr_prompt, max_tokens=950, temperature=0.2)

        st.success(f"Assessment Complete for **{active_student_name}**! Detected Level: **{level}** ({correct}/{total} correct • {pct}%). Open the **'2️⃣ Personalized Roadmap'** tab to view your plan!")

# ==============================================================================
# TAB 2: PERSONALIZED ROADMAP & PROGRESS TRACKER
# ==============================================================================
with tab2:
    active_level = st.session_state.assessed_level or "Beginner"
    # Use the domain/hours that were active when the roadmap was generated; fall back to current sidebar values
    display_domain = st.session_state.roadmap_domain or selected_domain
    display_hours = st.session_state.roadmap_hours if st.session_state.ai_roadmap else daily_hours
    courses_sub, milestones_sub, _ = retrieve_grounded_context(display_domain, active_level)

    # Top KPI Metrics Row
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"<div class='metric-card'><h3>{active_level}</h3><p>Current Skill Level</p></div>", unsafe_allow_html=True)
    with c2:
        st.markdown(f"<div class='metric-card'><h3>{display_hours} hrs/day</h3><p>Study Pace</p></div>", unsafe_allow_html=True)
    with c3:
        completed_count = len([m for m in milestones_sub["milestone_id"] if m in st.session_state.completed_milestones])
        total_m = len(milestones_sub)
        st.markdown(f"<div class='metric-card'><h3>{completed_count}/{total_m}</h3><p>Milestones Done</p></div>", unsafe_allow_html=True)
    with c4:
        st.markdown(f"<div class='metric-card'><h3>{len(courses_sub)}</h3><p>Matched Courses</p></div>", unsafe_allow_html=True)

    st.write("")
    col_left, col_right = st.columns([1.25, 1])

    with col_left:
        st.markdown(f"### 🤖 IBM Granite Study Plan for {active_student_name}")
        if st.session_state.ai_roadmap:
            st.markdown(st.session_state.ai_roadmap)
            st.download_button(
                label="📥 Download Roadmap (.md)",
                data=st.session_state.ai_roadmap,
                file_name=f"{active_student_name.replace(' ', '_')}_{selected_domain.replace(' ', '_')}_Pathway.md",
                mime="text/markdown",
            )
        else:
            st.info("Complete the quiz in the **'1️⃣ Skill Assessment'** tab first, or click the button below to generate a roadmap directly.")
            if st.button("⚡ Generate Quick Roadmap Without Quiz", type="primary"):
                rag_context = format_rag_context_text(courses_sub, milestones_sub)
                sys_prompt = (
                    "You are PathCraft AI, an IBM Granite academic pathway planner. "
                    "Use only the provided catalog in simple, beginner-friendly English. "
                    "Always write full Course Titles and Platforms—never output internal IDs like CRS-101 or RM-501."
                )
                usr_prompt = (
                    f"Create a personalized {active_level} roadmap for {active_student_name} in {selected_domain} "
                    f"({daily_hours} hrs/day, Goal: {active_target_goal}).\n\n{rag_context}"
                )
                with st.spinner("Generating roadmap with IBM Granite..."):
                    st.session_state.ai_roadmap = generate_granite_response(sys_prompt, usr_prompt)
                st.rerun()

    with col_right:
        st.markdown("### ✅ Interactive Milestone Tracker")
        if milestones_sub.empty:
            st.info("No milestone data found for this domain and skill level. Complete the quiz in Tab 1 to unlock your personalized milestones.")
        else:
            # Build a lookup of course_id → title for resolving CRS codes in milestone cards
            courses_full_df, _, _ = load_datasets()
            course_title_map = dict(zip(courses_full_df["course_id"], courses_full_df["title"] + " on " + courses_full_df["platform"]))

            for _, row in milestones_sub.iterrows():
                mid = row["milestone_id"]
                # Resolve internal CRS codes to human-readable course titles
                raw_ids = str(row["recommended_course_ids"])
                resolved_titles = ", ".join(
                    course_title_map.get(cid.strip(), cid.strip())
                    for cid in raw_ids.split(",")
                )
                st.markdown(
                    f"""
                    <div class="milestone-card">
                        <strong>Week {row['week_number']}: {row['module_title']}</strong><br/>
                        <span style="font-size:0.88rem; color:#334155;">🎯 {row['learning_objectives']}</span><br/>
                        <span style="font-size:0.84rem; color:#0369a1;">🛠️ <b>Mini-Project:</b> {row['mini_project_task']}</span><br/>
                        <span style="font-size:0.8rem; color:#64748b;">📚 {resolved_titles}</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                checked = st.checkbox(
                    f"Mark Week {row['week_number']} Complete",
                    value=(mid in st.session_state.completed_milestones),
                    key=f"chk_{mid}_{rc}",
                )
                if checked:
                    st.session_state.completed_milestones.add(mid)
                else:
                    st.session_state.completed_milestones.discard(mid)

# ==============================================================================
# TAB 3: ADAPTIVE AI MENTOR CHAT (DYNAMIC RE-PLANNER)
# ==============================================================================
with tab3:
    st.subheader("💬 Adaptive AI Mentor — Dynamic Roadmap Re-Planner")
    st.write(f"Ask IBM Granite to adjust **{active_student_name}**'s study pace, simplify difficult topics, or add new projects:")
    st.caption("💡 Tip: All recommended courses come from your verified knowledge base—view full course links anytime in Tab 4.")

    # Quick Action Chips — stored in session_state to survive the rerun triggered by button click
    if "pending_quick_prompt" not in st.session_state:
        st.session_state.pending_quick_prompt = None

    q_col1, q_col2, q_col3 = st.columns(3)
    with q_col1:
        if st.button("🐢 Make Pace Slower & Easier", use_container_width=True):
            st.session_state.pending_quick_prompt = "This roadmap feels a bit fast and challenging. Please add beginner bridge steps and slow down the weekly pace in very simple English."
    with q_col2:
        if st.button("⚡ Fast-Track for Internship", use_container_width=True):
            st.session_state.pending_quick_prompt = "I need to get ready for internship interviews in 3 weeks. Please fast-track this roadmap and highlight top-priority projects in simple English."
    with q_col3:
        if st.button("🛠️ Suggest Capstone Project", use_container_width=True):
            st.session_state.pending_quick_prompt = f"Suggest a unique, resume-worthy capstone project idea and recommended tech stack in {selected_domain} using simple, beginner-friendly language."

    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Consume the pending quick prompt (set by button) or use the chat input
    quick_prompt = st.session_state.pending_quick_prompt
    st.session_state.pending_quick_prompt = None
    user_msg = st.chat_input("Ask your AI mentor to adapt your roadmap or explain any concept...", key=f"chat_in_{rc}") or quick_prompt

    if user_msg:
        st.session_state.chat_history.append({"role": "user", "content": user_msg})
        with st.chat_message("user"):
            st.markdown(user_msg)

        active_level = st.session_state.assessed_level or "Beginner"
        courses_sub, milestones_sub, _ = retrieve_grounded_context(selected_domain, active_level)
        rag_context = format_rag_context_text(courses_sub, milestones_sub)

        sys_prompt = (
            "You are PathCraft AI, a friendly and patient Agentic AI mentor powered by IBM Granite. "
            "Always respond in very simple, clear, beginner-friendly English with short bullet points and practical steps. "
            "NEVER output internal catalog codes like 'CRS-145' or 'RM-534'—always write the full Course Title and Platform name instead "
            "(for example, say 'Cybersecurity Fundamentals on IBM SkillsBuild' instead of 'CRS-145'). "
            "Dynamically adjust the student's learning path based on their feedback, completed weeks, and verified course catalog."
        )
        usr_prompt = (
            f"Student: {active_student_name} | Domain: {selected_domain} | Level: {active_level} | Daily Hours: {daily_hours}\n"
            f"Completed Weeks Count: {len(st.session_state.completed_milestones)}\n"
            f"Current Roadmap Summary: {st.session_state.ai_roadmap[:1200]}\n\n"
            f"Verified Courses & Milestones:\n{rag_context}\n\n"
            f"Student Request: {user_msg}"
        )

        with st.chat_message("assistant"):
            with st.spinner("IBM Granite is adapting your pathway..."):
                reply = generate_granite_response(sys_prompt, usr_prompt, max_tokens=800, temperature=0.3)
                st.markdown(reply)
        st.session_state.chat_history.append({"role": "assistant", "content": reply})

# ==============================================================================
# TAB 4: VERIFIED COURSE CATALOG EXPLORER
# ==============================================================================
with tab4:
    courses_df, _, _ = load_datasets()
    st.subheader(f"📚 Verified Course & Resource Knowledge Base ({len(courses_df)} Courses)")

    f1, f2, f3 = st.columns(3)
    with f1:
        filter_domain = st.multiselect("Filter by Domain", options=domains, default=[selected_domain], key=f"f_dom_{rc}")
    with f2:
        filter_level = st.multiselect("Filter by Level", options=["Beginner", "Intermediate", "Advanced"], default=["Beginner", "Intermediate", "Advanced"], key=f"f_lvl_{rc}")
    with f3:
        search_kw = st.text_input("Search Skill or Title", placeholder="e.g., Python, React, IBM, Security...", key=f"f_kw_{rc}")

    filtered = courses_df.copy()
    if filter_domain:
        filtered = filtered[filtered["domain"].isin(filter_domain)]
    if filter_level:
        filtered = filtered[filtered["level"].isin(filter_level)]
    if search_kw.strip():
        kw = search_kw.strip().lower()
        filtered = filtered[
            filtered["title"].str.lower().str.contains(kw)
            | filtered["skills_covered"].str.lower().str.contains(kw)
            | filtered["platform"].str.lower().str.contains(kw)
        ]

    st.dataframe(
        filtered,
        use_container_width=True,
        hide_index=True,
        column_config={
            "url": st.column_config.LinkColumn("Course Link"),
            "duration_weeks": st.column_config.NumberColumn("Weeks", format="%d wks"),
        },
    )
