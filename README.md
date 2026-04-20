# Resume Analyzer (FastAPI + NLP) 

A FastAPI-based backend project that analyzes resumes against job descriptions using NLP.

---

## Features

* Extracts key skills from resume & job description
* Calculates match score using TF-IDF
* Identifies matched and missing skills
* Provides suggestions to improve resume

---

## Tech Stack

* FastAPI
* scikit-learn
* spaCy (NLP)

---

## How to Run

```bash
git clone <your-repo-link>
cd resume-analyzer
python -m venv venv
venv\Scripts\activate   # Windows
pip install -r backend/requirements.txt
uvicorn backend.main:app --reload
```

---

## API Endpoint

POST `/analyze`

Inputs:

* resume (file)
* job_description (text)

---

## Example Output

```json
{
  "match_score": 28.53,
  "matched_skills": ["python", "machine learning", "sql"],
  "missing_skills": ["docker"],
  "suggestions": ["Add docker to your resume"]
}
```
