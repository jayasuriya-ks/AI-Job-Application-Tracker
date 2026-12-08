import os
from flask import Flask,render_template,request, redirect, url_for
import mysql.connector
from dotenv import load_dotenv
from werkzeug.utils import secure_filename
from pypdf import PdfReader
import re

load_dotenv()

app = Flask(__name__)

def get_db_connection():
    connection = mysql.connector.connect(
        host = os.getenv("DB_HOST"),
        user = os.getenv("DB_USER"),
        password = os.getenv("DB_PASSWORD"),
        database = os.getenv("DB_NAME")
    )
    return connection


@app.route("/")
def home():
    search = request.args.get("search", "").strip()
    status = request.args.get("status", "").strip()

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM applications
        WHERE (company LIKE %s OR job_title LIKE %s)
        AND (%s = '' OR  status = %s)
        ORDER BY id DESC
        """,
                   (f"%{search}%",f"%{search}%", status, status)
                   )
    applications = cursor.fetchall()

    cursor.execute("""
    SELECT status, COUNT(*)
    FROM applications
    GROUP BY status
    """)

    status_counts = dict(cursor.fetchall())

    cursor.close()
    connection.close()

    return render_template(
        "index.html",
        applications = applications,
        search = search,
        status = status,
        status_counts = status_counts
    )

@app.route("/job-matcher", methods=["GET","POST"])
def job_matcher():
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT id, filename, skills FROM resumes ORDER BY id DESC"
    )
    resumes = cursor.fetchall()

    cursor.execute(
        "SELECT id, company, job_title, job_description FROM applications ORDER BY id DESC"
    )
    applications = cursor.fetchall()

    selected_resume = None
    selected_application = None

    match_score = 0
    matched_skills = []
    missing_skills = []
    job_skills = []


    if request.method == "POST":
        resume_id = request.form.get("resume_id")
        application_id = request.form.get("application_id")

        cursor.execute(
            "SELECT id, filename, skills FROM resumes WHERE id = %s", (resume_id,)
        )

        selected_resume = cursor.fetchone()

        cursor.execute(
            "SELECT id, company, job_title, job_description FROM applications WHERE id = %s", (application_id,)
        )

        selected_application = cursor.fetchone()

        match_score = 0
        matched_skills = []
        missing_skills = []
        job_skills = []

        if selected_resume  and selected_application:
            resume_skills = selected_resume[2] or ""
            job_description = selected_application[3] or ""

            # Skills the matcher knows how to recognize in job descriptions
            known_skills = [
                "Python", "SQL", "Django", "Flask", "MySQL",
                "AWS", "Git", "Docker", "REST APIs", "Java",
                "C++", "JavaScript", "HTML", "CSS", "Machine Learning",
                "NLP", "TensorFlow", "PyTorch", "Linux"
            ]

            # Skills found in the resume
            resume_skill_list = [
                skill.strip()
                for skill in resume_skills.split(",")
                if skill.strip()
            ]


            for skill in known_skills:
                pattern = r"\b" + re.escape(skill) + r"\b"

                if re.search(pattern, job_description, re.IGNORECASE):
                    job_skills.append(skill)

            # Compare resume skills against job requirements
            for skill in job_skills:
                if any(
                        skill.lower() == resume_skill.lower()
                        for resume_skill in resume_skill_list
                ):
                    matched_skills.append(skill)
                else:
                    missing_skills.append(skill)

            if job_skills:
                match_score = round(
                    len(matched_skills) / len(job_skills) * 100
                )
    cursor.close()
    connection.close()

    return render_template(
            "job_matcher.html",
            resumes = resumes,
            applications = applications,
            selected_resume = selected_resume,
            selected_application = selected_application,
            match_score = match_score,
            matched_skills = matched_skills,
            missing_skills = missing_skills,
            job_skills = job_skills
                )


@app.route("/applications", methods = ["POST"])
def add_application():

    company = request.form["company"].strip()
    job_title = request.form["job_title"].strip()
    job_location = request.form.get("job_location", "").strip()
    job_url = request.form.get("job_url", "").strip()
    job_description = request.form.get("job_description", "").strip()
    application_date = request.form["application_date"]
    status = request.form.get("status","Applied")
    notes = request.form.get("notes", "").strip()

    if not company or not job_title:
        return "Company and job title are required.", 400

    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        query = """
          INSERT INTO applications (
              company,
              job_title,
              job_location,
              job_url,
              job_description,
              application_date,
              status,
              notes
              ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
        """

        values = (
            company,
            job_title,
            job_location or None,
            job_url or None,
            job_description or None,
            application_date,
            status,
            notes or None
        )

        cursor.execute(query, values)
        connection.commit()

    finally:
        if connection.is_connected():
            cursor.close()
        connection.close()

    return redirect(url_for("home"))

@app.route("/applications/<int:application_id>/edit")
def edit_application(application_id):

    connection =get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT * FROM applications WHERE id =%s",
            (application_id,)
        )
        application = cursor.fetchone()

        if application is None:
            return "Application not found", 404

    finally:
        if connection.is_connected():
            cursor.close()
        connection.close()

    return render_template(
        "edit.html",
        application= application
    )


@app.route("/applications/<int:application_id>/update", methods = ["POST"])
def update_application(application_id):

    company = request.form["company"].strip()
    job_title = request.form["job_title"].strip()
    job_location = request.form.get("job_location", "").strip()
    job_url = request.form.get("job_url", "").strip()
    job_description = request.form.get("job_description", "").strip()
    application_date = request.form["application_date"]
    status = request.form.get("status","Applied")
    notes = request.form.get("notes", "").strip()

    if not company or not job_title:
        return "Company and job title are required.", 400

    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        query = """
          UPDATE applications 
          SET company = %s,
              job_title = %s,
              job_location = %s,
              job_url = %s,
              job_description = %s,
              application_date = %s,
              status = %s,
              notes = %s
          WHERE id = %s
        """

        values = (
            company,
            job_title,
            job_location or None,
            job_url or None,
            job_description or None,
            application_date,
            status,
            notes or None,
            application_id
        )

        cursor.execute(query, values)
        connection.commit()

        if cursor.rowcount == 0:
            return "Application not found.", 404

    finally:
        if connection.is_connected():
            cursor.close()
        connection.close()

    return redirect(url_for("home"))

@app.route("/applications/<int:application_id>/delete", methods=["POST"])
def delete_application(application_id):
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM applications WHERE id = %s",
        (application_id,)
    )

    connection.commit()
    cursor.close()
    connection.close()

    return redirect("/")


@app.route("/db-check")
def db_check():
    connection = get_db_connection()
    try:
        cursor = connection.cursor()
        cursor.execute("SELECT DATABASE()")

        database_name = cursor.fetchone()[0]

        return f'Connected to MySQL database : {database_name}'

    finally:
        if connection.is_connected():
            cursor.close()
        connection.close()

def extract_resume_details(resume_text):
    #Extract email
    email_match =re.search(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
        resume_text
    )
    email = email_match.group(0) if email_match else "Not found"

    #Extract phone number
    phone_match = re.search(
        r"(\+?\d[\d\s().-]{7,}\d)",
        resume_text
    )
    phone = phone_match.group(0).strip() if phone_match else "Not found"

    #Identify skills from a predefined list
    skills_list = [
        "Python", "Flask", "Django", "MySQL", "SQL", "Pandas", "Numpy", "scikit-learn",
        "TensorFlow", "PyTorch", "OpenAI", "LangChain", "REST API", "Git", "Docker",
        "AWS", "HTML", "CSS","JavaSript"]

    found_skills = []

    #Normalize whitespace from PDF text
    normalized_text = re.sub(r"\s+"," ",resume_text)

    for skill in skills_list:
        #Match multi-word skills even if the PDF has line breaks
        skill_pattern = r"\s+".join(
            re.escape(word) for word in skill.split()
        )

        pattern = r"\b"+ skill_pattern + r"\b"

        if re.search(pattern, normalized_text, re.IGNORECASE):
            found_skills.append(skill)

    return {
        "email": email,
        "phone": phone,
        "skills": found_skills
    }


@app.route("/upload-resume", methods=["POST"])
def upload_resume():
    if 'resume' not in request.files:
        return "No file was uploaded."

    file = request.files['resume']

    if file.filename == "":
        return "Please choose a PDF file."

    if not file.filename.lower().endswith(".pdf"):
        return "Please upload a PDF file.", 400

    filename = secure_filename(file.filename)

    os.makedirs("uploads", exist_ok=True)
    file_path = os.path.join("uploads", filename)
    file.save(file_path)

    try:
        reader = PdfReader(file_path)
        resume_text = ""

        for page in reader.pages:
            resume_text += page.extract_text() or ""

    except Exception:
        os.remove(file_path)
        return "Could not read this PDF. Please upload a valid PDF file. ", 400

    if not resume_text.strip():
        os.remove(file_path)
        return "No extractable text found in this PDF. Please upload a text-based PDF. ", 400


    resume_details = extract_resume_details(resume_text)

    # Save extracted resume details in MySQL
    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        skills_text = ",".join(resume_details["skills"])

        cursor.execute(
            """
            INSERT INTO resumes
            (filename, email, phone, skills, resume_text)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (
                filename,
                resume_details["email"],
                resume_details["phone"],
                skills_text,
                resume_text
            )
        )

        connection.commit()

    except Exception:
        if os.path.exists(file_path):
            os.remove(file_path)

        return "Could not save resume details. Please try again.", 500

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()

    return render_template("resume_result.html",
                           resume_text=resume_text,
                           resume_details = resume_details)

@app.route("/resumes")
def view_resumes():
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
    SELECT id, filename, email, phone, skills, uploaded_at 
    FROM resumes
    ORDER BY id DESC
    """)

    resumes = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template("resumes.html", resumes = resumes)

@app.route("/resumes/<int:resume_id>")
def view_resume(resume_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(""
                   "SELECT filename, resume_text FROM resumes WHERE id= %s", (resume_id,)
                   )

    resume = cursor.fetchone()

    cursor.close()
    connection.close()

    if resume is None:
        return "Resume not found", 404

    return render_template(
        "resume_detail.html",
        filename = resume[0],
        resume_text = resume[1]
    )

@app.route("/delete-resume/<int:resume_id>", methods = ["POST"])
def delete_resume(resume_id):
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM resumes WHERE id = %s", (resume_id,)
    )

    connection.commit()
    cursor.close()
    connection.close()

    return redirect("/resumes")


if __name__=="__main__":
    app.run(debug=True)