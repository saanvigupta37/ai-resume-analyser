import streamlit as st
import pdfplumber
from transformers import pipeline
import re

st.set_page_config(page_title="AI Resume Analyzer", page_icon="🤖", layout="wide")

# Dark theme
st.markdown("""
<style>
    .stApp { background-color: #0a192f !important; }
    h1, h2, h3, p, div, label { color: #e6f1ff !important; }
    .stTextInput input { background-color: #112240 !important; color: white !important; }
    .stButton button { background-color: #1e3a5f !important; color: white !important; }
</style>
""", unsafe_allow_html=True)

st.title("🤖 AI Resume Analyzer")
st.caption("Powered by Hugging Face AI - Free & Open Source")

# Load AI models (cached for performance)
@st.cache_resource
def load_models():
    with st.spinner("Loading AI models... (first time takes 1-2 minutes)"):
        try:
            # Zero-shot classification - predicts job role without training
            classifier = pipeline("zero-shot-classification", 
                                model="facebook/bart-large-mnli")
            
            # Named Entity Recognition - finds skills, companies, degrees
            ner = pipeline("ner", 
                          model="dslim/bert-base-NER",
                          aggregation_strategy="simple")
            
            # Summarization - extracts key points
            summarizer = pipeline("summarization", 
                                 model="facebook/bart-large-cnn")
            
            return classifier, ner, summarizer
        except Exception as e:
            st.error(f"Error loading models: {e}")
            return None, None, None

def extract_text(uploaded_file):
    with pdfplumber.open(uploaded_file) as pdf:
        text = " ".join([page.extract_text() or "" for page in pdf.pages])
    return text

def extract_skills_from_entities(entities):
    skills_keywords = ['python', 'java', 'javascript', 'react', 'django', 'flask', 
                      'tensorflow', 'pytorch', 'sql', 'mongodb', 'aws', 'docker',
                      'kubernetes', 'git', 'html', 'css', 'node', 'angular', 'vue']
    
    skills = []
    for entity in entities:
        word = entity['word'].lower()
        if word in skills_keywords:
            skills.append(word.title())
    
    # Also check text for skills
    return list(set(skills))

def analyze_resume_ai(text, classifier, ner, summarizer):
    # 1. Predict job role using AI
    job_roles = ["Data Scientist", "Software Engineer", "Web Developer", 
                 "Product Manager", "DevOps Engineer", "Data Analyst"]
    
    role_result = classifier(text[:3000], job_roles)
    predicted_role = role_result['labels'][0]
    confidence = role_result['scores'][0]
    
    # 2. Extract entities (skills, companies, etc.)
    entities = ner(text[:2000])
    skills = extract_skills_from_entities(entities)
    
    # 3. Get key strengths using summarization
    try:
        summary = summarizer(text[:2000], max_length=80, min_length=30, do_sample=False)
        key_strength = summary[0]['summary_text']
    except:
        key_strength = "AI analysis complete. Review detailed results below."
    
    # 4. Determine experience level
    exp_years = 0
    exp_patterns = [
        (r'(\d+)\+?\s*years? of experience', lambda x: int(x)),
        (r'experience:?\s*(\d+)\+?\s*years?', lambda x: int(x)),
    ]
    for pattern, func in exp_patterns:
        match = re.search(pattern, text.lower())
        if match:
            exp_years = func(match.group(1))
            break
    
    if exp_years >= 5:
        level = "Senior"
    elif exp_years >= 2:
        level = "Mid-Level"
    elif 'internship' in text.lower():
        level = "Entry Level (with internship)"
    else:
        level = "Entry Level"
    
    # 5. Calculate AI confidence score
    completeness = 0
    sections = ['education', 'experience', 'projects', 'skills']
    for section in sections:
        if section in text.lower():
            completeness += 10
    
    ai_score = min(int(confidence * 70) + completeness, 100)
    
    return {
        'role': predicted_role,
        'confidence': confidence,
        'skills': skills,
        'level': level,
        'strength': key_strength,
        'score': ai_score,
        'exp_years': exp_years
    }

# Load AI models
classifier, ner, summarizer = load_models()

# Sidebar
with st.sidebar:
    st.markdown("### About")
    st.info("""
    **Real AI Models Used:**
    - BART for role classification
    - BERT for skill extraction
    - Zero-shot learning (no training data needed)
    
    **This is 100% free and runs locally!**
    """)

# Main upload
st.header("Upload Resume")
uploaded = st.file_uploader("Choose PDF", type=["pdf"])

if uploaded and classifier:
    with st.spinner("🧠 AI is analyzing your resume..."):
        text = extract_text(uploaded)
        result = analyze_resume_ai(text, classifier, ner, summarizer)
    
    # Display results
    st.success("✅ AI Analysis Complete!")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("🎯 AI Predicted Role", result['role'])
    with col2:
        st.metric("📊 AI Confidence", f"{result['confidence']:.0%}")
    with col3:
        st.metric("💪 Skills Found", len(result['skills']))
    with col4:
        st.metric("📈 Experience Level", result['level'])
    
    st.progress(result['score']/100)
    
    # AI Explanation
    st.subheader("🤖 AI Analysis")
    st.write(f"**Key Strength:** {result['strength']}")
    
    if result['exp_years'] > 0:
        st.write(f"**Detected Experience:** ~{result['exp_years']} years")
    
    # Skills
    st.subheader("🔧 Skills Detected by AI")
    if result['skills']:
        st.write(", ".join(result['skills']))
    else:
        st.write("Try uploading a clearer resume format")
    
    # AI Recommendations
    st.subheader("💡 AI Recommendations")
    if result['confidence'] < 0.5:
        st.write("• Your resume needs more relevant keywords for the role")
    if result['score'] < 60:
        st.write("• Add more sections: Education, Experience, Projects")
    if len(result['skills']) < 3:
        st.write("• List more technical skills relevant to your field")
    if result['exp_years'] == 0 and 'internship' not in text.lower():
        st.write("• Add internship or project experience")
    
    st.balloons()
    
elif uploaded and not classifier:
    st.error("AI models couldn't load. Please check your internet and try again.")
else:
    st.info("👈 Upload a PDF resume to see AI in action!")

# Footer
st.markdown("---")
st.caption("Powered by Hugging Face Transformers | Free AI Models")
