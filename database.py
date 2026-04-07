import mysql.connector

# ------------------ CONNECTION ------------------
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="YOUR PASSWORD",
        database="resume_db"
    )

# ------------------ RECRUITERS ------------------
def insert_recruiter(name, email, password_hash):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO Recruiters (name, email, password_hash)
        VALUES (%s, %s, %s)
    """, (name, email, password_hash))

    conn.commit()
    recruiter_id = cursor.lastrowid

    cursor.close()
    conn.close()
    return recruiter_id


# ------------------ SKILLS ------------------
def get_or_create_skill(skill_name):
    if not skill_name:
        return None

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT skill_id FROM Skills WHERE skill_name=%s", (skill_name,))
    result = cursor.fetchone()

    if result:
        skill_id = result[0]
    else:
        cursor.execute("""
            INSERT INTO Skills (skill_name, category)
            VALUES (%s, 'Technical')
        """, (skill_name,))
        conn.commit()
        skill_id = cursor.lastrowid

    cursor.close()
    conn.close()
    return skill_id


# ------------------ CANDIDATES ------------------
def insert_candidate(first_name, last_name, email, phone, resume_path):
    conn = get_connection()
    cursor = conn.cursor()

    # Check if email already exists
    cursor.execute("SELECT candidate_id FROM Candidates WHERE email = %s", (email,))
    existing = cursor.fetchone()

    if existing:
        # Email already exists → return existing ID
        candidate_id = existing[0]
        cursor.close()
        conn.close()
        return candidate_id

    # Insert new record if email not found
    cursor.execute("""
        INSERT INTO Candidates 
        (first_name, last_name, email, phone, resume_path)
        VALUES (%s, %s, %s, %s, %s)
    """, (first_name, last_name, email, phone, resume_path))

    conn.commit()
    candidate_id = cursor.lastrowid

    cursor.close()
    conn.close()
    return candidate_id


def get_proficiency(years):
        if years >= 5:
            return "Expert"
        elif years >= 2:
            return "Intermediate"
        else:
            return "Beginner"


# ------------------ CANDIDATE SKILLS ------------------
def insert_candidate_skills(candidate_id, skills_list,  experience_years):
    conn = get_connection()
    cursor = conn.cursor()

    for skill in skills_list:
        if not skill:
            continue

        skill_id = get_or_create_skill(skill)

        years = experience_years  
        level = get_proficiency(years)

        cursor.execute("""
            INSERT IGNORE INTO Candidate_Skills 
            (candidate_id, skill_id, years_experience, proficiency_level)
            VALUES (%s, %s, %s, %s)
        """, (candidate_id, skill_id, years, level))

    conn.commit()
    cursor.close()
    conn.close()
    print("DB RECEIVED EXPERIENCE:", experience_years)

# ------------------ JOB POSTINGS ------------------
def insert_job_posting(recruiter_id, job_title, job_description, min_experience):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO Job_Postings 
        (recruiter_id, job_title, job_description, min_experience_years, posted_date)
        VALUES (%s, %s, %s, %s, CURDATE())
    """, (recruiter_id, job_title, job_description, min_experience))

    conn.commit()
    job_id = cursor.lastrowid

    cursor.close()
    conn.close()
    return job_id


# ------------------ JOB REQUIREMENTS ------------------
def insert_job_requirements(job_id, skills_list):
    conn = get_connection()
    cursor = conn.cursor()

    for skill in skills_list:
        if not skill:
            continue

        skill_id = get_or_create_skill(skill)

        cursor.execute("""
            INSERT IGNORE INTO Job_Requirements 
            (job_id, skill_id, is_mandatory)
            VALUES (%s, %s, TRUE)
        """, (job_id, skill_id))

    conn.commit()
    cursor.close()
    conn.close()


# ------------------ FETCH DATA (FOR DISPLAY) ------------------
def get_all_candidates():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM Candidates")
    data = cursor.fetchall()

    cursor.close()
    conn.close()
    return data


def get_all_jobs():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM Job_Postings")
    data = cursor.fetchall()

    cursor.close()
    conn.close()
    return data


def get_any_recruiter_id():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT recruiter_id FROM recruiters LIMIT 1")
    result = cursor.fetchone()

    cursor.close()
    conn.close()

    return result[0] if result else None