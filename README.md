# AI Resume Analyser

A skill-based resume analyser that extracts technical skills from PDF resumes and matches them to job roles using a weighted scoring system.

## Features

- **PDF Resume Parsing** - Extract text from any PDF resume
- **Skill Extraction** - Detects 50+ technical skills
- **Role Matching** - Compares skills against 12+ job roles
  - Essential skills: 70% weight
  - Bonus skills: 30% weight
- **Job Description Matcher** - Paste any job description to see match percentage
- **Resume Score Breakdown** - ATS, Skills, Projects, Experience, Formatting
- **ATS Optimization Tips** - Expert advice to improve your resume

## Supported Roles

- Full Stack Developer
- Frontend / Backend Developer
- Software Engineer
- Data Scientist / Data Analyst
- DevOps / Cloud Architect
- Product Manager
- QA Engineer
- Mobile Developer

## Live Demo

[https://ai-resume-analyser-6efbkf4jw5jaikqewgeshs.streamlit.app/](https://ai-resume-analyser-6efbkf4jw5jaikqewgeshs.streamlit.app/)

## Local Setup

bash
git clone https://github.com/saanvigupta37/ai-resume-analyser.git
cd ai-resume-analyser
pip install -r requirements.txt
streamlit run app.py

# Scoring Methodology
Essential Skills (70%) - Must-have skills for the role

Bonus Skills (30%) - Nice-to-have skills

Total Score = (Essential Match × 70) + (Bonus Match × 30)

# Author
Saanvi Gupta

# Built with Streamlit
