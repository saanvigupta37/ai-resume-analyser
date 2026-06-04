import streamlit as st
import pdfplumber
from transformers import pipeline
import re
import base64
from datetime import datetime

st.set_page_config(page_title="FullStack AI Resume Analyzer", page_icon="⚡", layout="wide")

# Modern FullStack Developer Theme
st.markdown("""
<style>
    /* Gradient background */
    .stApp {
        background: linear-gradient(135deg, #0a0f1f 0%, #0f172a 100%) !important;
    }
    
    /* Glowing text effect */
    h1, h2, h3 {
        background: linear-gradient(135deg, #60a5fa, #a78bfa);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-weight: 700 !important;
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: rgba(15, 23, 42, 0.95) !important;
        backdrop-filter: blur(10px);
        border-right: 1px solid rgba(96, 165, 250, 0.2);
    }
    
    /* Card-like containers */
    .metric-card {
        background: rgba(30, 41, 59, 0.7);
        border-radius: 16px;
        padding: 1rem;
        border: 1px solid rgba(96, 165, 250, 0.2);
        backdrop-filter: blur(10px);
        transition: transform 0.2s;
    }
    .metric-card:hover {
        transform: translateY(-5px);
        border-color: #60a5fa;
    }
    
    /* Skill tags */
    .skill-tag {
        background: linear-gradient(135deg, #3b82f6, #8b5cf6);
        padding: 6px 14px;
        border-radius: 20px;
        display: inline-block;
        margin: 4px;
        font-size: 0.85rem;
        font-weight: 500;
        color: white;
    }
    
    /* Buttons */
    .stButton button {
        background: linear-gradient(135deg, #3b82f6, #8b5cf6) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.5rem 1.5rem !important;
        font-weight: 600 !important;
        transition: all 0.3s !important;
    }
    .stButton button:hover {
        transform: scale(1.05);
        box-shadow: 0 0 20px rgba(59,130,246,0.4);
    }
    
    /* File uploader */
    .stFileUploader {
        background: rgba(30, 41, 59, 0.5);
        border-radius: 16px;
        border: 2px dashed #3b82f6;
        padding: 2rem;
    }
    
    /* Metrics */
    [data-testid="stMetricValue"] {
        font-size: 2.5rem !important;
        font-weight: 700 !important;
        background: linear-gradient(135deg, #60a5fa, #a78bfa);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    /* Progress bar */
    .stProgress > div > div {
        background: linear-gradient(90deg, #3b82f6, #8b5cf6) !important;
    }
    
    /* Code-like text */
    .tech-stack {
        font-family: 'Monaco', 'Courier New', monospace;
        color: #60a5fa;
    }
    
    /* Footer */
    .footer {
        text-align: center;
        padding: 2rem;
        color: #64748b;
        font-size: 0.8rem;
    }
</style>
""", unsafe_allow_html=True)

# Header
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    st.markdown("# ⚡ FullStack AI Resume Analyzer")
    st.markdown("<p style='text-align: center; color: #94a3b8;'>AI-powered analysis for modern developers</p>", unsafe_allow_html=True)

@st.cache_resource
def load_ai():
    with st.spinner("🚀 Loading AI model..."):
        try:
            classifier = pipeline("zero-shot-classification", 
                                 model="typeform/distilbert-base-uncased-mnli")
            return classifier
        except Exception as e:
            st.error(f"Error loading AI: {e}")
            return None

def extract_text(uploaded_file):
    with pdfplumber.open(uploaded_file) as pdf:
        return " ".join([page.extract_text() or "" for page in pdf.pages])

# FullStack specific skill categories
FULLSTACK_SKILLS = {
    "Frontend": ['react', 'angular', 'vue', 'nextjs', 'html5', 'css3', 'tailwind', 'typescript', 'javascript'],
    "Backend": ['nodejs', 'python', 'java', 'go', 'rust', 'django', 'flask', 'spring', 'express'],
    "Database": ['postgresql', 'mongodb', 'mysql', 'redis', 'elasticsearch', 'dynamodb'],
    "DevOps": ['docker', 'kubernetes', 'aws', 'azure', 'gcp', 'jenkins', 'github-actions', 'terraform'],
    "Tools": ['git', 'figma', 'postman', 'jira', 'vscode', 'webpack', 'vite']
}

def analyze_resume(text, classifier):
    # AI role prediction
    tech_roles = [
        "Full Stack Developer", "Frontend Developer", "Backend Developer",
        "DevOps Engineer", "Software Engineer", "React Developer", "Node.js Developer"
    ]
    result = classifier(text[:2000], tech_roles)
    predicted_role = result['labels'][0]
    confidence = result['scores'][0]
    
    # FullStack skill detection
    detected_skills = {}
    all_skills = []
    for category, skills in FULLSTACK_SKILLS.items():
        found = [s.title() for s in skills if s.lower() in text.lower()]
        if found:
            detected_skills[category] = found
            all_skills.extend(found)
    
    # Calculate FullStack score
    score = 0
    sections = {
        'frontend': 20 if any(s.lower() in text.lower() for s in FULLSTACK_SKILLS["Frontend"]) else 0,
        'backend': 20 if any(s.lower() in text.lower() for s in FULLSTACK_SKILLS["Backend"]) else 0,
        'database': 15 if any(s.lower() in text.lower() for s in FULLSTACK_SKILLS["Database"]) else 0,
        'devops': 15 if any(s.lower() in text.lower() for s in FULLSTACK_SKILLS["DevOps"]) else 0,
        'experience': 15 if 'experience' in text.lower() else 0,
        'projects': 15 if 'project' in text.lower() else 0,
    }
    score = sum(sections.values())
    
    # Generate recommendations
    recommendations = []
    if sections['frontend'] < 20:
        recommendations.append("Add more frontend skills (React, Vue, Angular, Tailwind)")
    if sections['backend'] < 20:
        recommendations.append("Showcase backend expertise (Node.js, Python, databases)")
    if sections['database'] < 15:
        recommendations.append("Include database skills (PostgreSQL, MongoDB, Redis)")
    if sections['devops'] < 15:
        recommendations.append("Add DevOps experience (Docker, AWS, CI/CD)")
    if confidence < 0.6:
        recommendations.append("Add more specific tech stack keywords to improve matching")
    
    return predicted_role, confidence, detected_skills, all_skills, score, recommendations, sections

classifier = load_ai()

# Sidebar - Tech Stack Info
with st.sidebar:
    st.markdown("### 🛠️ Tech Stack")
    st.markdown("""
    <div style='background: #1e293b; padding: 1rem; border-radius: 12px;'>
        <p style='color: #60a5fa;'><b>Frontend</b><br>React, Vue, Angular, Next.js, TypeScript</p>
        <p style='color: #a78bfa;'><b>Backend</b><br>Node.js, Python, Go, Django, Express</p>
        <p style='color: #34d399;'><b>Database</b><br>PostgreSQL, MongoDB, Redis, MySQL</p>
        <p style='color: #f472b6;'><b>DevOps</b><br>Docker, Kubernetes, AWS, CI/CD</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    st.markdown("### 📊 How it works")
    st.info("""
    1. Upload your resume (PDF)
    2. AI analyzes your tech stack
    3. Get FullStack compatibility score
    4. Receive personalized recommendations
    """)

# Main content
uploaded = st.file_uploader("📄 Upload Resume (PDF)", type=["pdf"], help="Supports PDF format only")

if uploaded and classifier:
    with st.spinner("🧠 AI is analyzing your resume..."):
        text = extract_text(uploaded)
        role, confidence, detected_skills, all_skills, score, recommendations, sections = analyze_resume(text, classifier)
    
    st.success("✅ Analysis Complete!")
    
    # Top metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("🎯 Predicted Role", role, delta=f"{confidence:.0%} confidence")
    with col2:
        st.metric("📊 FullStack Score", f"{score}%", delta="Target: 80%+")
    with col3:
        st.metric("💻 Skills Found", len(all_skills))
    with col4:
        st.metric("⚡ Tech Categories", len([c for c, s in detected_skills.items() if s]))
    
    # Progress bar
    st.progress(score/100)
    
    # Skill categories breakdown
    st.markdown("### 🔧 Tech Stack Breakdown")
    cols = st.columns(5)
    category_colors = {
        "Frontend": "#60a5fa",
        "Backend": "#a78bfa", 
        "Database": "#34d399",
        "DevOps": "#f472b6",
        "Tools": "#fbbf24"
    }
    
    for i, (category, skills) in enumerate(detected_skills.items()):
        with cols[i % 5]:
            st.markdown(f"""
            <div style='background: rgba(30,41,59,0.5); border-radius: 12px; padding: 0.5rem; text-align: center;'>
                <p style='color: {category_colors.get(category, "#94a3b8")}; font-weight: bold;'>{category}</p>
                <p style='font-size: 0.8rem;'>{len(skills)} skills</p>
            </div>
            """, unsafe_allow_html=True)
    
    # Detailed skills
    st.markdown("### 🛠️ Detected Skills")
    for category, skills in detected_skills.items():
        with st.expander(f"📁 {category} ({len(skills)} skills)"):
            tags = "".join([f'<span class="skill-tag">{s}</span>' for s in skills])
            st.markdown(tags, unsafe_allow_html=True)
    
    # Section analysis
    st.markdown("### 📋 Resume Sections")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Frontend Stack**")
        st.progress(sections['frontend']/20)
        st.markdown("**Backend Stack**")
        st.progress(sections['backend']/20)
        st.markdown("**Database Skills**")
        st.progress(sections['database']/15)
    with col2:
        st.markdown("**DevOps Skills**")
        st.progress(sections['devops']/15)
        st.markdown("**Experience Section**")
        st.progress(sections['experience']/15)
        st.markdown("**Projects Section**")
        st.progress(sections['projects']/15)
    
    # Recommendations
    if recommendations:
        st.markdown("### 💡 Recommendations to Improve")
        for rec in recommendations:
            st.markdown(f"• {rec}")
    else:
        st.success("🎉 Excellent FullStack profile! You're ready for senior roles.")
    
    # AI Confidence note
    st.caption(f"🤖 AI Confidence: {confidence:.0%} - Based on DistilBERT transformer model")
    
    st.balloons()
    
elif uploaded and not classifier:
    st.error("AI model failed to load. Please check your internet connection.")
else:
    st.info("""
    ### 🚀 Ready to analyze your resume?
    
    Upload your PDF resume to get:
    - **AI-powered role prediction** using transformer models
    - **FullStack compatibility score** (Frontend + Backend + Database + DevOps)
    - **Tech stack breakdown** with categorized skills
    - **Personalized recommendations** to improve
    """)

# Footer
st.markdown("""
<div class='footer'>
    <p>Powered by 🤖 DistilBERT | Built for FullStack Developers</p>
</div>
""", unsafe_allow_html=True)
