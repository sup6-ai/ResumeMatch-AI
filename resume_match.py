# ============================================
#  ResumeMatch AI - Resume & JD Match Analyzer
#  Run: pip install -r requirements.txt
#  Then: python app.py
# ============================================

from flask import Flask, request, render_template_string
import re
import os
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from PyPDF2 import PdfReader

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

SKILL_KEYWORDS = [
    'python', 'java', 'javascript', 'sql', 'html', 'css', 'react', 'node',
    'flask', 'django', 'aws', 'docker', 'git', 'machine learning',
    'data analysis', 'rest api', 'mongodb', 'mysql', 'postgresql',
    'pandas', 'numpy', 'communication', 'leadership', 'problem solving'
]

# ---------------- CORE LOGIC ----------------

def clean_text(text):
    return re.sub(r'\s+', ' ', text.lower())

def extract_keywords(text, top_n=20):
    words = re.findall(r'[a-zA-Z+#.]+', text.lower())
    stopwords = {'the', 'and', 'a', 'an', 'in', 'to', 'of', 'for', 'with',
                 'on', 'is', 'are', 'you', 'your', 'will', 'we', 'our'}
    words = [w for w in words if w not in stopwords and len(w) > 2]
    return [word for word, count in Counter(words).most_common(top_n)]

def extract_text_from_pdf(filepath):
    reader = PdfReader(filepath)
    return "".join(page.extract_text() or "" for page in reader.pages)

def analyze_resume(resume_text, job_description):
    resume_clean = clean_text(resume_text)
    jd_clean = clean_text(job_description)

    # 1. Match score using TF-IDF + Cosine Similarity
    vectorizer = TfidfVectorizer()
    tfidf = vectorizer.fit_transform([resume_clean, jd_clean])
    similarity = cosine_similarity(tfidf[0:1], tfidf[1:2])[0][0]
    match_score = round(similarity * 100, 1)

    # 2. Keyword comparison
    jd_keywords = extract_keywords(job_description)
    found = [kw for kw in jd_keywords if kw in resume_clean]
    missing = [kw for kw in jd_keywords if kw not in resume_clean]

    # 3. Skill detection
    skills_found = [s for s in SKILL_KEYWORDS if s in resume_clean]
    skills_missing = [s for s in SKILL_KEYWORDS if s in jd_clean and s not in resume_clean]

    # 4. Verdict
    if match_score >= 70:
        verdict = "Strong match! Likely to pass ATS screening."
    elif match_score >= 45:
        verdict = "Moderate match. Add the missing keywords to improve."
    else:
        verdict = "Weak match. Tailor this resume heavily for this role."

    return {
        'match_score': match_score,
        'verdict': verdict,
        'found_keywords': found,
        'missing_keywords': missing,
        'skills_found': skills_found,
        'skills_missing': skills_missing,
    }

# ---------------- WEB PAGES ----------------

INDEX_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>ResumeMatch AI</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body class="bg-light">
<div class="container mt-5" style="max-width: 800px;">
    <h1 class="text-center mb-2">🤖 ResumeMatch AI</h1>
    <p class="text-center text-muted mb-4">Check how well your resume matches a job description</p>

    {% if error %}<div class="alert alert-danger">{{ error }}</div>{% endif %}

    <form method="POST" action="/analyze" enctype="multipart/form-data" class="card p-4 shadow-sm">
        <div class="mb-3">
            <label class="form-label">Upload Resume (PDF or TXT)</label>
            <input type="file" name="resume_file" class="form-control" accept=".pdf,.txt">
        </div>
        <div class="mb-3">
            <label class="form-label">Or paste resume text</label>
            <textarea name="resume_text" class="form-control" rows="6"></textarea>
        </div>
        <div class="mb-3">
            <label class="form-label">Job Description</label>
            <textarea name="job_description" class="form-control" rows="6" required></textarea>
        </div>
        <button type="submit" class="btn btn-primary btn-lg">Analyze Match</button>
    </form>
</div>
</body>
</html>
"""

RESULTS_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>Results — ResumeMatch AI</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body class="bg-light">
<div class="container mt-4" style="max-width: 800px;">

    <div class="card p-4 shadow-sm text-center mb-4">
        <h2>Match Score</h2>
        <div class="display-1 fw-bold
            {% if results.match_score >= 70 %}text-success
            {% elif results.match_score >= 45 %}text-warning
            {% else %}text-danger{% endif %}">
            {{ results.match_score }}%
        </div>
        <p class="lead">{{ results.verdict }}</p>
    </div>

    <div class="card p-4 shadow-sm mb-3">
        <h4>✅ Keywords Found</h4>
        {% for kw in results.found_keywords %}
            <span class="badge bg-success m-1">{{ kw }}</span>
        {% else %}
            <p class="text-muted">None found.</p>
        {% endfor %}
    </div>

    <div class="card p-4 shadow-sm mb-3">
        <h4>❌ Missing Keywords (add these!)</h4>
        {% for kw in results.missing_keywords %}
            <span class="badge bg-danger m-1">{{ kw }}</span>
        {% else %}
            <p class="text-muted">None — great job!</p>
        {% endfor %}
    </div>

    <div class="card p-4 shadow-sm mb-3">
        <h4>🛠️ Skills Detected</h4>
        {% for s in results.skills_found %}
            <span class="badge bg-primary m-1">{{ s }}</span>
        {% else %}
            <p class="text-muted">None detected.</p>
        {% endfor %}
        {% if results.skills_missing %}
            <h6 class="mt-3">In job but missing from resume:</h6>
            {% for s in results.skills_missing %}
                <span class="badge bg-warning text-dark m-1">{{ s }}</span>
            {% endfor %}
        {% endif %}
    </div>

    <a href="/" class="btn btn-secondary mb-5">← Analyze Another</a>
</div>
</body>
</html>
"""

# ---------------- ROUTES ----------------

@app.route('/')
def home():
    return render_template_string(INDEX_PAGE, error=None)

@app.route('/analyze', methods=['POST'])
def analyze():
    resume_text = ""

    if 'resume_file' in request.files and request.files['resume_file'].filename != '':
        file = request.files['resume_file']
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(filepath)

        if file.filename.lower().endswith('.pdf'):
            resume_text = extract_text_from_pdf(filepath)
        else:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                resume_text = f.read()
    else:
        resume_text = request.form.get('resume_text', '')

    job_description = request.form.get('job_description', '')

    if not resume_text.strip() or not job_description.strip():
        return render_template_string(INDEX_PAGE, error="Please provide both a resume and a job description.")

    results = analyze_resume(resume_text, job_description)
    return render_template_string(RESULTS_PAGE, results=results)

if __name__ == '__main__':
    app.run(debug=True)
