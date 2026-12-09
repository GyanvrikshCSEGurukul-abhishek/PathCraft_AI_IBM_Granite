# PathCraft AI — Agentic AI for Personalized Course Pathways
**AICTE-2026 | IBM SkillsBuild Internship Final Project (Problem Statement No. 12)**

## Overview
**PathCraft AI** is an interactive, RAG-grounded Agentic AI learning coach powered by **IBM watsonx.ai** and **IBM Granite** (`ibm/granite-3-8b-instruct`). It evaluates a student's current proficiency via a diagnostic quiz, retrieves verified courses and milestones from structured datasets, and dynamically adapts study plans based on student feedback.

## Project Structure
```text
PathCraft_Agentic_AI/
├── .env                    # <-- Paste your IBM API Key, URL & Project ID here!
├── .env.example            # Template config file
├── app.py                  # Attractive & responsive Streamlit web application
├── requirements.txt        # Python dependencies
├── README.md               # Documentation & setup guide
├── data/
│   ├── courses_catalog.csv # 110 verified courses across 10 tech domains
│   ├── assessment_bank.csv # 110 weighted diagnostic MCQ questions
│   └── domain_roadmaps.csv # 110 structured weekly milestones & mini-projects
└── src/
    ├── ibm_client.py       # IBM watsonx.ai Granite connection module
    └── rag_engine.py       # Skill evaluator & CSV RAG context retriever
```

## Quick Start (3 Steps)
1. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
2. **Add Your IBM watsonx.ai Credentials:**
   Copy `.env.example` to `.env` in the root folder, then open it and paste your credentials:
   ```bash
   cp .env.example .env
   ```
   ```env
   WATSONX_API_KEY="your_ibm_cloud_api_key"
   WATSONX_URL="https://us-south.ml.cloud.ibm.com"
   WATSONX_PROJECT_ID="your_watsonx_project_id"
   WATSONX_MODEL_ID="ibm/granite-3-8b-instruct"
   ```
3. **Run the Application:**
   ```bash
   streamlit run app.py
   ```
