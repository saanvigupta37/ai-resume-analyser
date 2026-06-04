import streamlit as st
import pdfplumber
import re
from collections import Counter

st.set_page_config(page_title="AI Resume Analyzer", page_icon="📄", layout="wide")

st.markdown("""
<style>
    .stApp { background-color: #0a192f; }
    h1, h2, h3, p, div, label { color: #e6f1ff; }
    .stTextInput input, .stSelectbox select, .stTextArea textarea { 
        background-color: #112240; 
        color: white; 
        border: 1px solid #1e3a5f; 
    }
    .stButton button { 
        background-color: #1e3a5f; 
        color: white; 
        border: none; 
        border-radius: 8px; 
        width: 100%;
    }
    .stButton button:hover {
        background-color: #2a4a7a;
    }
    [data-testid="stMetricValue"] { color: #64ffda; }
    .skill-badge {
        display: inline-block;
        background: #1e3a5f;
        color: #64ffda;
        padding: 4px 12px;
        border-radius: 20px;
        margin: 4px;
        font-size: 14px;
    }
    .metric-card {
        background: #112240;
        padding: 15px;
        border-radius: 12px;
        text-align: center;
        border: 1px solid #1e3a5f;
    }
    .info-box {
        background: #112240;
        padding: 20px;
        border-radius: 12px;
        margin: 10px 0;
    }
    .rank-1 { color: #ffd700; font-size: 28px; }
    .rank-2 { color: #c0c0c0; font-size: 24px; }
    .rank-3 { color: #cd7f32; font-size: 22px; }
</style>
""", unsafe_allow_html=True)

# Store resume data in session state
if 'resume_text' not in st.session_state:
    st.session_state.resume_text = None
if 'resume_skills' not in st.session_state:
    st.session_state.resume_skills = []
if 'role_scores' not in st.session_state:
    st.session_state.role_scores = {}

# Role-based skill requirements (weighted system)
ROLE_SKILLS = {
    "Full Stack Developer": {
        "essential": ["react", "nodejs", "express", "mongodb", "postgresql", "javascript", "html", "css"],
        "bonus": ["typescript", "docker", "aws", "graphql", "nextjs", "tailwind", "git"]
    },
    "Frontend Developer": {
        "essential": ["react", "angular", "vue", "javascript", "html", "css", "typescript"],
        "bonus": ["nextjs", "tailwind", "redux", "jest", "figma"]
    },
    "Backend Developer": {
        "essential": ["python", "java", "nodejs", "express", "sql", "mongodb", "api"],
        "bonus": ["docker", "aws", "redis", "graphql", "microservices"]
    },
    "Software Engineer": {
        "essential": ["python", "java", "javascript", "git", "sql", "algorithms"],
        "bonus": ["react", "docker", "aws", "system design", "c++", "go"]
    },
    "Data Scientist": {
        "essential": ["python", "pandas", "numpy", "sql", "machine learning", "statistics"],
        "bonus": ["tensorflow", "pytorch", "scikit-learn", "tableau", "spark"]
    },
    "DevOps Engineer": {
        "essential": ["docker", "kubernetes", "aws", "jenkins", "linux", "ci/cd"],
        "bonus": ["terraform", "ansible", "prometheus", "grafana", "azure"]
    },
    "Product Manager": {
        "essential": ["agile", "scrum", "product", "roadmap", "user research", "analytics"],
        "bonus": ["jira", "figma", "sql", "a/b testing", "leadership"]
    },
    "QA Engineer": {
        "essential": ["testing", "automation", "selenium", "jest", "cypress", "jira"],
        "bonus": ["performance testing", "security testing", "postman", "ci/cd"]
    },
    "Mobile Developer": {
        "essential": ["swift", "kotlin", "android", "ios", "react native", "flutter"],
        "bonus": ["firebase", "graphql", "sqlite", "ux design"]
    },
    "Data Analyst": {
        "essential": ["sql", "excel", "python", "tableau", "power bi", "statistics"],
        "bonus": ["pandas", "numpy", "data visualization", "communication"]
    },
    "Cloud Architect": {
        "essential": ["aws", "azure", "gcp", "cloud", "infrastructure", "security"],
        "bonus": ["terraform", "kubernetes", "networking", "cost optimization"]
    },
    "Security Engineer": {
        "essential": ["security", "network security", "encryption", "vulnerability", "compliance"],
        "bonus": ["penetration testing", "owasp", "siem", "cloud security"]
    }
}

def extract_text(file):
    with pdfplumber.open(file) as pdf:
        return " ".join([page.extract_text() or "" for page in pdf.pages])

def detect_skills(text):
    all_skills = set()
    for role_data in ROLE_SKILLS.values():
        all_skills.update(role_data["essential"])
        all_skills.update(role_data["bonus"])
    
    found = []
    for skill in all_skills:
        if skill.lower() in text.lower():
            found.append(skill.title())
    return list(set(found))

def calculate_role_scores(skills_lower, text_lower):
    scores = {}
    
    for role, requirements in ROLE_SKILLS.items():
        essential_match = 0
        essential_total = len(requirements["essential"])
        
        for skill in requirements["essential"]:
            if skill in skills_lower or skill in text_lower:
                essential_match += 1
        
        bonus_match = 0
        bonus_total = len(requirements["bonus"])
        
        for skill in requirements["bonus"]:
            if skill in skills_lower or skill in text_lower:
                bonus_match += 1
        
        # Weighted score: essential (70%), bonus (30%)
        essential_score = (essential_match / essential_total) * 70 if essential_total > 0 else 0
        bonus_score = (bonus_match / bonus_total) * 30 if bonus_total > 0 else 0
        
        total_score = essential_score + bonus_score
        scores[role] = round(total_score, 1)
    
    return dict(sorted(scores.items(), key=lambda x: x[1], reverse=True))

def extract_job_title(text):
    titles = ['software engineer', 'full stack', 'frontend', 'backend', 'data scientist',
              'product manager', 'devops', 'qa engineer', 'ui designer', 'ux designer',
              'data analyst', 'security engineer', 'cloud architect', 'mobile developer']
    for title in titles:
        if title in text.lower():
            return title.title()
    return None

def check_sections(text):
    return {
        "Education": "education" in text.lower() or "degree" in text.lower(),
        "Experience": "experience" in text.lower() or "work" in text.lower(),
        "Projects": "project" in text.lower(),
        "Skills": "skills" in text.lower() or "technologies" in text.lower(),
        "Certifications": "certification" in text.lower() or "certificate" in text.lower()
    }

def calculate_breakdown(skills, sections):
    return {
        "ATS": 85 if len(skills) > 5 else 60,
        "Skills": min(len(skills) * 5, 100),
        "Projects": 90 if sections["Projects"] else 40,
        "Experience": 85 if sections["Experience"] else 45,
        "Format": 80
    }

def generate_feedback(text, skills, top_roles):
    feedback = []
    
    if skills:
        top_role = top_roles[0][0] if top_roles else "Unknown"
        
        # Get missing skills for top role
        missing = []
        for role_data in ROLE_SKILLS.values():
            for skill in role_data["essential"]:
                if skill not in text.lower():
                    missing.append(skill.title())
            break  # Only check first role's essential skills
        
        missing = list(set(missing))[:5]
        if missing:
            feedback.append(f"Consider adding these skills for {top_role}: {', '.join(missing)}")
    
    if len(skills) < 6:
        feedback.append(f"Add {6 - len(skills)} more technical skills")
    
    if "docker" not in text.lower():
        feedback.append("Add containerization experience (Docker, Kubernetes)")
    
    if "test" not in text.lower():
        feedback.append("Include testing frameworks in your skills")
    
    if "git" not in text.lower():
        feedback.append("Add version control (Git) to your skills")
    
    if not feedback:
        feedback = ["Your resume looks solid. Focus on quantifiable achievements."]
    
    return feedback

# Sidebar Menu
with st.sidebar:
    st.markdown("## Navigation")
    menu = st.radio("", ["Resume Analysis", "Job Description Matcher", "Resume Tips", "About"])
    st.markdown("---")
    st.markdown("### How it works")
    st.markdown("- Weighted skill matching")
    st.markdown("- 12+ job roles supported")
    st.markdown("- Essential skills (70%) + Bonus skills (30%)")
    st.markdown("---")
    st.caption("Version 3.0 | Skill-Based Matching")

# Resume Analysis Tab
if menu == "Resume Analysis":
    st.title("Resume Analysis")
    st.caption("Upload your resume. Get accurate role matching based on your skills.")
    
    uploaded = st.file_uploader("Choose a PDF file", type=["pdf"])
    
    if uploaded:
        with st.spinner("Analyzing your resume..."):
            text = extract_text(uploaded)
            st.session_state.resume_text = text
            skills = detect_skills(text)
            st.session_state.resume_skills = skills
            skills_lower = [s.lower() for s in skills]
            
            # Calculate scores for all roles
            role_scores = calculate_role_scores(skills_lower, text.lower())
            st.session_state.role_scores = role_scores
            
            # Get top 3 roles
            top_roles = list(role_scores.items())[:3]
            
            sections = check_sections(text)
            breakdown = calculate_breakdown(skills, sections)
            overall_score = sum(breakdown.values()) // 5
            
            extracted_title = extract_job_title(text)
        
        # Display results
        st.success("Analysis complete!")
        
        # Top 3 Role Matches
        st.subheader("Top Role Matches")
        
        medals = ["🥇", "🥈", "🥉"]
        colors = ["#ffd700", "#c0c0c0", "#cd7f32"]
        
        for i, (role, score) in enumerate(top_roles):
            col1, col2, col3 = st.columns([1, 3, 1])
            with col2:
                st.markdown(f"""
                <div class="metric-card">
                    <p style="font-size: 20px;">{medals[i]} {role}</p>
                    <p style="font-size: 32px; color: {colors[i]}; font-weight: bold;">{score}%</p>
                    <p style="font-size: 12px;">Match Score</p>
                </div>
                """, unsafe_allow_html=True)
        
        # Score Breakdown
        st.subheader("Score Breakdown")
        c1, c2, c3, c4, c5 = st.columns(5)
        with c1:
            st.metric("ATS", f"{breakdown['ATS']}%")
        with c2:
            st.metric("Skills", f"{breakdown['Skills']}%")
        with c3:
            st.metric("Projects", f"{breakdown['Projects']}%")
        with c4:
            st.metric("Experience", f"{breakdown['Experience']}%")
        with c5:
            st.metric("Format", f"{breakdown['Format']}%")
        
        st.progress(overall_score/100)
        st.caption(f"**Overall Score:** {overall_score}%")
        
        # Resume Sections
        st.subheader("Resume Sections")
        sec_cols = st.columns(5)
        for i, (name, present) in enumerate(sections.items()):
            with sec_cols[i]:
                status = "Present" if present else "Missing"
                color = "#64ffda" if present else "#f472b6"
                st.markdown(f"**{name}**<br><span style='color: {color};'>{status}</span>", unsafe_allow_html=True)
        
        # Skills
        st.subheader("Skills Detected")
        if skills:
            badges = "".join([f'<span class="skill-badge">{s}</span>' for s in sorted(skills)])
            st.markdown(badges, unsafe_allow_html=True)
        else:
            st.info("No technical skills detected.")
        
        # All role scores (expandable)
        with st.expander("View all role matches"):
            for role, score in role_scores.items():
                st.markdown(f"{role}: {score}%")
                st.progress(score/100)
        
        # Feedback
        st.subheader("Recommendations")
        feedback = generate_feedback(text, skills, top_roles)
        for fb in feedback:
            st.markdown(f"- {fb}")
        
    else:
        st.markdown("""
        <div class="info-box">
            <h3>How it works</h3>
            <p>1. Upload your resume in PDF format</p>
            <p>2. System extracts your technical skills</p>
            <p>3. Weighted matching against 12+ job roles</p>
            <p>4. Essential skills = 70%, Bonus skills = 30%</p>
            <p>5. Get accurate role predictions</p>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("""
            <div class="info-box">
                <h3>Supported Roles</h3>
                <p>- Full Stack Developer</p>
                <p>- Frontend / Backend Developer</p>
                <p>- Software Engineer</p>
                <p>- Data Scientist / Data Analyst</p>
                <p>- DevOps / Cloud Architect</p>
                <p>- Product Manager</p>
                <p>- QA / Security Engineer</p>
                <p>- Mobile Developer</p>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown("""
            <div class="info-box">
                <h3>Scoring Method</h3>
                <p><strong>Essential Skills (70%)</strong><br>Must-have skills for the role</p>
                <p><strong>Bonus Skills (30%)</strong><br>Nice-to-have skills</p>
                <p><strong>Example</strong><br>Full Stack with React, Node, SQL → 85% match</p>
            </div>
            """, unsafe_allow_html=True)

# Job Description Matcher Tab
elif menu == "Job Description Matcher":
    st.title("Job Description Matcher")
    st.caption("Paste a job description to see how well your resume matches.")
    
    if st.session_state.resume_text is None:
        st.warning("Please upload your resume first in the Resume Analysis tab.")
    else:
        jd = st.text_area("Paste Job Description", height=250, 
                         placeholder="Paste the job description here...")
        
        if jd and st.button("Calculate Match"):
            with st.spinner("Analyzing match..."):
                resume_skills = [s.lower() for s in st.session_state.resume_skills]
                jd_skills = detect_skills(jd)
                jd_skills_lower = [s.lower() for s in jd_skills]
                
                if jd_skills_lower:
                    matched = [s for s in jd_skills_lower if s in resume_skills]
                    missing = [s for s in jd_skills_lower if s not in resume_skills]
                    match_score = int((len(matched) / len(jd_skills_lower)) * 100)
                else:
                    match_score, matched, missing = 0, [], []
                
                col1, col2 = st.columns(2)
                with col1:
                    if match_score >= 70:
                        st.markdown(f'<p style="color: #4ade80; font-size: 48px;">{match_score}%</p>', unsafe_allow_html=True)
                        st.markdown('<p style="color: #4ade80;">Strong Match</p>', unsafe_allow_html=True)
                    elif match_score >= 40:
                        st.markdown(f'<p style="color: #fbbf24; font-size: 48px;">{match_score}%</p>', unsafe_allow_html=True)
                        st.markdown('<p style="color: #fbbf24;">Moderate Match</p>', unsafe_allow_html=True)
                    else:
                        st.markdown(f'<p style="color: #f87171; font-size: 48px;">{match_score}%</p>', unsafe_allow_html=True)
                        st.markdown('<p style="color: #f87171;">Weak Match</p>', unsafe_allow_html=True)
                
                with col2:
                    st.metric("Skills Required", len(jd_skills))
                    st.metric("Skills Matched", len(matched))
                
                st.subheader("Matched Skills")
                if matched:
                    badges = "".join([f'<span class="skill-badge">{s.title()}</span>' for s in matched])
                    st.markdown(badges, unsafe_allow_html=True)
                else:
                    st.info("No matching skills found")
                
                st.subheader("Missing Skills")
                if missing:
                    badges = "".join([f'<span class="skill-badge" style="background: #f87171; color: white;">{s.title()}</span>' for s in missing])
                    st.markdown(badges, unsafe_allow_html=True)
                else:
                    st.success("You have all the required skills!")
                
                st.subheader("Recommendations")
                if missing:
                    st.markdown(f"**Add these skills:** {', '.join([s.title() for s in missing[:5]])}")
                if match_score < 50:
                    st.markdown("**Tailor your resume** with keywords from the job description")
                
                st.progress(match_score/100)

# Resume Tips Tab
elif menu == "Resume Tips":
    st.title("Resume Tips")
    st.caption("Expert advice to improve your resume.")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div class="info-box">
            <h3>Dos</h3>
            <p>- Use bullet points for achievements</p>
            <p>- Include quantifiable results (%, numbers)</p>
            <p>- Tailor skills to target role</p>
            <p>- Keep format simple and ATS-friendly</p>
            <p>- Add links to GitHub and LinkedIn</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="info-box">
            <h3>Donts</h3>
            <p>- Don't use tables or columns</p>
            <p>- Don't include headshots or graphics</p>
            <p>- Don't exceed 2 pages</p>
            <p>- Don't use generic objectives</p>
            <p>- Don't list irrelevant skills</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="info-box">
        <h3>ATS Optimization Checklist</h3>
        <p>- [ ] Use standard section headings (Experience, Education, Skills)</p>
        <p>- [ ] Include keywords from job description</p>
        <p>- [ ] Save as PDF (not DOCX)</p>
        <p>- [ ] Avoid special characters and formatting</p>
        <p>- [ ] Spell out acronyms at first use</p>
    </div>
    """, unsafe_allow_html=True)

# About Tab
elif menu == "About":
    st.title("About")
    
    st.markdown("""
    <div class="info-box">
        <h3>AI Resume Analyzer</h3>
        <p><strong>How it works:</strong></p>
        <p>- Weighted skill-based matching system</p>
        <p>- 12+ job roles with essential and bonus skills</p>
        <p>- Essential skills = 70% of score</p>
        <p>- Bonus skills = 30% of score</p>
        <p>- Accurate role prediction without hallucination</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
        <div class="info-box">
            <h3>For Job Seekers</h3>
            <p>Get accurate feedback on your resume. Understand which roles match your skills.</p>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div class="info-box">
            <h3>For Recruiters</h3>
            <p>Quickly screen resumes against role requirements. Save time on initial filtering.</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    st.caption("Built by Saanvi Gupta | Weighted Skill-Based Matching")
