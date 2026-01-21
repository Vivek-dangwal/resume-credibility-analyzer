import streamlit as st
import re
import PyPDF2

# ---------- BASIC FUNCTIONS ----------

skill_list = [
    "python", "machine learning", "deep learning", "nlp",
    "computer vision", "sql", "excel", "aws", "azure",
    "gcp", "hadoop", "spark", "big data"
]

buzzwords = [
    "ai", "ml", "deep learning", "nlp", "big data",
    "blockchain", "genai", "llm", "web3", "metaverse"
]

def clean_text(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", "", text)
    return re.sub(r"\s+", " ", text).strip()

def extract_skills(text):
    return [s for s in skill_list if s in text]

def detect_skill_inflation(resume_skills, jd_skills):
    extra = [s for s in resume_skills if s not in jd_skills]
    ratio = len(extra) / max(len(jd_skills), 1)
    return extra, ratio

def extract_experience_years(text):
    years = re.findall(r"(\d+)\s+years?", text)
    return max(map(int, years), default=0)

def experience_penalty(years):
    if years > 7:
        return 30, "Unrealistically high experience claimed."
    elif years > 5:
        return 20, "Experience seems high for early-career role."
    elif years > 3:
        return 10, "Experience slightly higher than expected."
    return 0, "Experience appears reasonable."

def buzzword_penalty(text):
    count = sum(text.count(b) for b in buzzwords)
    if count >= 8:
        return 25, "Heavy buzzword stuffing detected."
    elif count >= 4:
        return 15, "Moderate buzzword usage."
    return 0, "Buzzword usage normal."

def credibility_from_inflation(ratio):
    score = 100
    if ratio > 1.5:
        score -= 40
    elif ratio > 1.0:
        score -= 25
    elif ratio > 0.5:
        score -= 15
    return score

# ---------- STREAMLIT UI ----------

st.set_page_config(page_title="Resume Credibility Analyzer", layout="centered")
st.title("📄 AI Resume Credibility Analyzer")
st.write("Upload resume PDF and paste the job description. Click once to analyze.")

# ----- PDF Upload -----
uploaded_file = st.file_uploader("📌 Upload Resume PDF", type=["pdf"])

resume_text = ""
if uploaded_file is not None:
    pdf_reader = PyPDF2.PdfReader(uploaded_file)
    for page in pdf_reader.pages:
        resume_text += page.extract_text() + " "

# ----- Job Description -----
jd_text = st.text_area("📌 Paste Job Description Here", height=150)

# ----- Analyze Button -----
if st.button("🔍 Analyze Resume"):
    if resume_text and jd_text:
        resume = clean_text(resume_text)
        jd = clean_text(jd_text)

        resume_skills = extract_skills(resume)
        jd_skills = extract_skills(jd)

        extra_skills, inflation_ratio = detect_skill_inflation(resume_skills, jd_skills)
        base_score = credibility_from_inflation(inflation_ratio)

        experience_years = extract_experience_years(resume)
        exp_penalty, exp_reason = experience_penalty(experience_years)

        buzz_pen, buzz_reason = buzzword_penalty(resume)

        final_score = max(0, base_score - exp_penalty - buzz_pen)

        # ---------- OUTPUT ----------
        st.subheader("✅ Results")
        st.metric("Resume Credibility Score", f"{final_score}/100")

        st.subheader("🧠 Analysis Explanation")
        st.write(f"- **Experience Claimed:** {experience_years} years")
        st.write(f"- {exp_reason}")
        st.write(f"- {buzz_reason}")

        if extra_skills:
            st.write("⚠️ **Extra Skills Detected:**")
            st.write(", ".join(extra_skills))

        st.subheader("📌 Recommendation")
        if final_score < 50:
            st.error("High risk profile – manual HR review recommended.")
        elif final_score < 75:
            st.warning("Moderate risk – verify skills during interview.")
        else:
            st.success("Low risk – resume appears credible.")

    else:
        st.warning("Please upload a PDF and paste the job description.")
