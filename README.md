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

## Project  Screenshot

![1st Screenshot](https://raw.githubusercontent.com/GyanvrikshCSEGurukul-abhishek/PathCraft_AI_IBM_Granite/b165b44e1038af8cc24672bcb8f4bf02f872008c/project%20screenshot/01.png)

![2nd Screenshot](https://raw.githubusercontent.com/GyanvrikshCSEGurukul-abhishek/PathCraft_AI_IBM_Granite/b165b44e1038af8cc24672bcb8f4bf02f872008c/project%20screenshot/02.png)

![3rd Screenshot](https://raw.githubusercontent.com/GyanvrikshCSEGurukul-abhishek/PathCraft_AI_IBM_Granite/b165b44e1038af8cc24672bcb8f4bf02f872008c/project%20screenshot/03.png)

![4th Screenshot](https://raw.githubusercontent.com/GyanvrikshCSEGurukul-abhishek/PathCraft_AI_IBM_Granite/b165b44e1038af8cc24672bcb8f4bf02f872008c/project%20screenshot/04.png)

![5th Screenshot](https://raw.githubusercontent.com/GyanvrikshCSEGurukul-abhishek/PathCraft_AI_IBM_Granite/b165b44e1038af8cc24672bcb8f4bf02f872008c/project%20screenshot/05.png)

![6th Screenshot](https://raw.githubusercontent.com/GyanvrikshCSEGurukul-abhishek/PathCraft_AI_IBM_Granite/b165b44e1038af8cc24672bcb8f4bf02f872008c/project%20screenshot/06.png)

![7th Screenshot](https://raw.githubusercontent.com/GyanvrikshCSEGurukul-abhishek/PathCraft_AI_IBM_Granite/b165b44e1038af8cc24672bcb8f4bf02f872008c/project%20screenshot/07.png)

![8th Screenshot](https://raw.githubusercontent.com/GyanvrikshCSEGurukul-abhishek/PathCraft_AI_IBM_Granite/b165b44e1038af8cc24672bcb8f4bf02f872008c/project%20screenshot/08.png)

![9th Screenshot](https://raw.githubusercontent.com/GyanvrikshCSEGurukul-abhishek/PathCraft_AI_IBM_Granite/b165b44e1038af8cc24672bcb8f4bf02f872008c/project%20screenshot/09.png)

![10th Screenshot](https://raw.githubusercontent.com/GyanvrikshCSEGurukul-abhishek/PathCraft_AI_IBM_Granite/b165b44e1038af8cc24672bcb8f4bf02f872008c/project%20screenshot/10.png)

![11th Screenshot](https://raw.githubusercontent.com/GyanvrikshCSEGurukul-abhishek/PathCraft_AI_IBM_Granite/b165b44e1038af8cc24672bcb8f4bf02f872008c/project%20screenshot/11.png)

![12th Screenshot](https://raw.githubusercontent.com/GyanvrikshCSEGurukul-abhishek/PathCraft_AI_IBM_Granite/b165b44e1038af8cc24672bcb8f4bf02f872008c/project%20screenshot/12.png)

![13th Screenshot](https://raw.githubusercontent.com/GyanvrikshCSEGurukul-abhishek/PathCraft_AI_IBM_Granite/b165b44e1038af8cc24672bcb8f4bf02f872008c/project%20screenshot/13.png)

![14th Screenshot](https://raw.githubusercontent.com/GyanvrikshCSEGurukul-abhishek/PathCraft_AI_IBM_Granite/b165b44e1038af8cc24672bcb8f4bf02f872008c/project%20screenshot/14.png)

![15th Screenshot](https://raw.githubusercontent.com/GyanvrikshCSEGurukul-abhishek/PathCraft_AI_IBM_Granite/b165b44e1038af8cc24672bcb8f4bf02f872008c/project%20screenshot/15.png)

![16th Screenshot](https://raw.githubusercontent.com/GyanvrikshCSEGurukul-abhishek/PathCraft_AI_IBM_Granite/b165b44e1038af8cc24672bcb8f4bf02f872008c/project%20screenshot/16.png)

![17th Screenshot](https://raw.githubusercontent.com/GyanvrikshCSEGurukul-abhishek/PathCraft_AI_IBM_Granite/b165b44e1038af8cc24672bcb8f4bf02f872008c/project%20screenshot/17.png)

![18th Screenshot](https://raw.githubusercontent.com/GyanvrikshCSEGurukul-abhishek/PathCraft_AI_IBM_Granite/b165b44e1038af8cc24672bcb8f4bf02f872008c/project%20screenshot/18.png)

![19th Screenshot](https://raw.githubusercontent.com/GyanvrikshCSEGurukul-abhishek/PathCraft_AI_IBM_Granite/b165b44e1038af8cc24672bcb8f4bf02f872008c/project%20screenshot/19.png)

![20th Screenshot](https://raw.githubusercontent.com/GyanvrikshCSEGurukul-abhishek/PathCraft_AI_IBM_Granite/b165b44e1038af8cc24672bcb8f4bf02f872008c/project%20screenshot/20.png)



