import re
import spacy
from pdfminer.high_level import extract_text
from docx import Document

nlp = spacy.load("en_core_web_sm")

def extract_text_from_pdf(file_path):
    return extract_text(file_path)

def extract_text_from_docx(file_path):
    doc = Document(file_path)
    return "\n".join([para.text for para in doc.paragraphs])

def extract_email(text):
    email = re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
    return email[0] if email else "Not Found"

def extract_phone(text):
    phone = re.findall(r"\+91[\s-]?\d{10}|\b\d{10}\b", text)
    return phone[0] if phone else "Not Found"

def extract_spacy_name(text):
    doc = nlp(text[:1000])  # only first part of resume
    for ent in doc.ents:
        if ent.label_ == "PERSON":
            return ent.text
    return "Name Not Found"


def extract_skills(text):

    text = text.lower()

    with open("skills.txt", "r") as file:
        skills_list = file.read().splitlines()

    found_skills = set()   # avoid duplicates

    for skill in skills_list:
        pattern = r"\b" + re.escape(skill.lower()) + r"\b"
        if re.search(pattern, text):
            found_skills.add(skill.strip())

    return ", ".join(found_skills)

def extract_education(text):

    text = text.lower()

    education_map = {
        "b.e": "Bachelor of Engineering",
        "be": "Bachelor of Engineering",
        "btech": "Bachelor of Technology",
        "b tech": "Bachelor of Technology",
        "mtech": "Master of Technology",
        "m tech": "Master of Technology",
        "bba": "Bachelor of Business Administration",
        "bca": "Bachelor of computer Application",
        "mba": "Master of Business Administration",
        "mca": "Master of Computer Applications",
        "bsc": "Bachelor of Science",
        "msc": "Master of Science",
        "phd": "PhD"
    }

    found = set()

    for key, value in education_map.items():
        if key in text:
            found.add(value)

    if found:
        return ", ".join(found)
    else:
        return "Education Not Detected"

    
def calculate_match(resume_skills, jd_text):

    jd_text = jd_text.lower()

    with open("skills.txt", "r") as file:
        skills_list = file.read().splitlines()

    jd_skills = set()

    # Extract JD skills
    for skill in skills_list:
        pattern = r"\b" + re.escape(skill.lower()) + r"\b"
        if re.search(pattern, jd_text):
            jd_skills.add(skill.strip())

    resume_skills = set([s.strip().lower() for s in resume_skills.split(",") if s])

    matched = resume_skills.intersection(set([s.lower() for s in jd_skills]))

    # Score
    score = int((len(matched) / len(jd_skills)) * 100) if jd_skills else 0

    threshold = 70
    status = "Selected" if score >= threshold else "Rejected"

    return score, list(matched), status

def extract_experience(text):
    import re
    from datetime import datetime

    text = text.lower()

    # Month mapping
    months = {
        "jan":1,"january":1,
        "feb":2,"february":2,
        "mar":3,"march":3,
        "apr":4,"april":4,
        "may":5,
        "jun":6,"june":6,
        "jul":7,"july":7,
        "aug":8,"august":8,
        "sep":9,"september":9,
        "oct":10,"october":10,
        "nov":11,"november":11,
        "dec":12,"december":12
    }

    # Match patterns like:
    # Jan 2021 - Mar 2023
    # June 2022 – Present
    pattern = r'([a-zA-Z]{3,9})\s*(\d{4})\s*[-–]\s*([a-zA-Z]{3,9}|present)\s*(\d{4})?'

    matches = re.findall(pattern, text)

    total_months = 0
    current_date = datetime.now()

    for start_month, start_year, end_month, end_year in matches:
        try:
            sm = months.get(start_month[:3], 1)
            sy = int(start_year)

            if end_month == "present":
                em = current_date.month
                ey = current_date.year
            else:
                em = months.get(end_month[:3], 1)
                ey = int(end_year)

            start = datetime(sy, sm, 1)
            end = datetime(ey, em, 1)

            diff = (end.year - start.year) * 12 + (end.month - start.month)
            total_months += max(diff, 0)

        except:
            continue

    # Convert to years
    years = round(total_months / 12)

    return years