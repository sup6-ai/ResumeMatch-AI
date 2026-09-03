ResumeMatch AI is a web application that helps job seekers optimize their resumes for Applicant Tracking Systems (ATS). Studies show ~75% of resumes are rejected by ATS software before a human ever sees them — usually because of missing keywords.

This tool lets users upload their resume and paste a job description, then instantly receives:

🎯 Match Score — a percentage similarity score calculated using TF-IDF vectorization and Cosine Similarity
🔑 Missing Keywords — important words from the job description that don't appear in the resume
🛠️ Skill Detection — identifies technical skills present in the resume and highlights required skills that are missing
📊 Verdict — an easy-to-understand assessment of the resume's readiness for that role
How It Works
Resume text is extracted (PDF/TXT) using PyPDF2
Both resume and job description are cleaned and tokenized
TF-IDF converts the text into numerical feature vectors
Cosine Similarity measures the semantic overlap between the two documents
Results are rendered with a color-coded score and actionable feedback
