import os
import re
from flask import Flask, render_template, request
from werkzeug.utils import secure_filename
from parser import *
import database
import time

def extract_name(text):
    lines = text.split("\n")

    for line in lines[:5]:  # check first 5 lines
        line = line.strip()

        # skip headings like Engineer, AI, etc.
        if len(line.split()) <= 3 and not any(word.lower() in line.lower() for word in ["engineer", "developer", "student", "ai", "machine"]):
            if re.match(r"^[A-Za-z ]+$", line):
                return line

    return "Unknown"

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload():
    file = request.files['resume']

    if file:
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        # Extract text
        if filename.endswith('.pdf'):
            text = extract_text_from_pdf(filepath)
        elif filename.endswith('.docx'):
            text = extract_text_from_docx(filepath)
        else:
            return "Unsupported file format"

        # Extract details
        name = extract_name(text)
        email = extract_email(text)
        if email == "Not Found":
            email = f"unknown_{int(time.time())}@temp.com"
        
        phone = extract_phone(text)
        if phone == "Not Found":
            phone = None
            
        skills = extract_skills(text)
        education = extract_education(text)

        print("Education:", education)

        experience_years = extract_experience(text)
        print("Extracted Experience:", experience_years)

        # JD matching
        jd = request.form.get('jd')

        job_title = request.form.get('job_title')
        experience = request.form.get('experience', 0)

        score, matched, status = calculate_match(skills, jd)

        # FIXED: Proper indentation (INSIDE function)
        name_parts = name.split()
        first_name = name_parts[0]
        last_name = name_parts[-1] if len(name_parts) > 1 else ""

        print("DEBUG BEFORE INSERT:")
        print("First Name:", first_name)
        print("Last Name:", last_name)
        print("Email:", email)
        print("Phone:", phone)
        print("Filepath:", filepath)

        # Insert into MySQL
        try:
            candidate_id = database.insert_candidate(
            first_name,
            last_name,
            email,
            phone,
            filepath
        )
        except Exception as e:
            return f"Error: {str(e)}", 500

        # Convert skills to list
        skills_list = []
        if skills:
            skills_list = [s.strip() for s in skills.split(",") if s.strip()]

        # Insert skills
        database.insert_candidate_skills(candidate_id, skills_list, experience_years)

        # ------------------ INSERT JOB DATA ------------------

        # Ensure values are never NULL
        job_title = job_title if 'job_title' in locals() and job_title else "Software Engineer"
        jd = jd if 'jd' in locals() and jd else "General skills required"
        experience = experience if 'experience' in locals() and experience else 0

        # Insert job posting
        job_id = database.insert_job_posting(
            recruiter_id = database.get_any_recruiter_id(),   # default recruiter
            job_title = job_title if job_title else "Fresher Job",
            job_description=jd,
            min_experience=experience
        )

        # Convert JD into skills list
        jd_skills_list = jd.split()

        # Insert job requirements
        database.insert_job_requirements(job_id, jd_skills_list)

        # RETURN RESULT (VERY IMPORTANT)
        return render_template(
    "result.html",
    name=name,
    email=email,
    phone=phone,
    skills=skills,
    education=education,
    score=score,
    status=status,
    matched=matched
)

    return "No file uploaded"


if __name__ == '__main__':
    app.run(debug=True, use_reloader=False)