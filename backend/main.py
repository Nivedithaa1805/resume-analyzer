from fastapi import FastAPI
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from fastapi import File, UploadFile, Form
import re
import io
import pdfplumber
import docx2txt
import tempfile
import spacy

nlp = spacy.load("en_core_web_sm")


SKILLS = [
    "python", "sql", "machine learning", "data analysis",
    "deep learning", "nlp", "pandas", "scikit-learn",
    "docker", "aws", "excel"
]


def extract_text_from_pdf(file):
    text = ""
    try:
        file_bytes = file.read()
        pdf_stream = io.BytesIO(file_bytes)

        with pdfplumber.open(pdf_stream) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""
    except Exception as e:
        print("PDF ERROR:", e)

    return text


def extract_text_from_docx(file):
    text = ""
    try:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=".docx") as tmp:
            tmp.write(file.read())
            tmp_path = tmp.name

        text = docx2txt.process(tmp_path)

    except Exception as e:
        print("DOCX ERROR:", e)

    return text


def extract_keywords(text):
    text = text.lower()

    # Remove punctuation
    text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)

    # Normalize spaces
    text = re.sub(r'\s+', ' ', text).strip()

    words = text.split()

    stopwords = set([
        "and", "or", "the", "a", "an", "in", "on", "for",
        "with", "to", "of", "by", "is", "are", "looking",
        "experience", "developer"
    ])

    filtered = [word for word in words if word not in stopwords]

    return list(set(filtered))


def extract_skills_nlp(text):
    doc = nlp(text.lower())

    found_skills = []

    # Check for multi-word skills first
    for skill in SKILLS:
        if skill in text.lower():
            found_skills.append(skill)

    return list(set(found_skills))


app = FastAPI()

# Request body structure


@app.get("/")
def home():
    return {"message": "Resume Analyzer API is running 🚀"}


print("Reached analyze function")


@app.post("/analyze")
async def analyze(
    resume_text: str = Form(...),
    job_description: str = Form(...)
):
    if not resume_text.strip():
        return {"error": "Resume text is empty"}

    print("RAW RESUME TEXT:", resume_text[:200])

    texts = [resume_text, job_description]

    vectorizer = TfidfVectorizer()
    vectors = vectorizer.fit_transform(texts)

    similarity = cosine_similarity(vectors[0:1], vectors[1:2])[0][0]
    score = round(similarity * 100, 2)

    resume_keywords = extract_skills_nlp(resume_text)
    jd_keywords = extract_skills_nlp(job_description)

    matched = []
    missing = []

    for jd_skill in jd_keywords:
        found = False
        for res_skill in resume_keywords:
            if jd_skill in res_skill or res_skill in jd_skill:
                found = True
                break

        if found:
            matched.append(jd_skill)
        else:
            missing.append(jd_skill)

    print("MATCHED:", matched)
    print("MISSING:", missing)

    return {
        "match_score": score,
        "matched_skills": matched[:10],
        "missing_skills": missing[:10],
        "suggestions": [f"Add {skill} to your resume" for skill in missing[:5]]
    }
