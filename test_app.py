from app import extract_resume_details
from pypdf import PdfWriter
from app import app
import io


def test_extract_email():
    resume_text = "Email: candidate@gmail.com"

    result = extract_resume_details(resume_text)

    assert result["email"] == "candidate@gmail.com"


def test_extract_phone():
    resume_text = "Phone: +91 9876543210"

    result = extract_resume_details(resume_text)

    assert result["phone"] == "+91 9876543210"


def test_extract_skills():
    resume_text = "Python Flask Django MySQL"

    result = extract_resume_details(resume_text)

    assert "Python" in result["skills"]
    assert "Flask" in result["skills"]
    assert "Django" in result["skills"]
    assert "MySQL" in result["skills"]


def test_missing_email_and_phone():
    resume_text = "Computer Science Graduate"

    result = extract_resume_details(resume_text)

    assert result["email"] == "Not found"
    assert result["phone"] == "Not found"


def test_extract_multi_word_skills():
    resume_text = "Experience with REST API"

    result = extract_resume_details(resume_text)

    assert "REST API" in result["skills"]


def test_extract_skills_case_insensitive():
    resume_text = "python FLASK django"

    result = extract_resume_details(resume_text)

    assert "Python" in result["skills"]
    assert "Flask" in result["skills"]
    assert "Django" in result["skills"]


def test_extract_skills_with_line_breaks():
    resume_text = "Python\nFlask\nDjango\nMySQL"

    result = extract_resume_details(resume_text)

    assert "Python" in result["skills"]
    assert "Flask" in result["skills"]
    assert "Django" in result["skills"]
    assert "MySQL" in result["skills"]

def test_extract_phone_with_country_code():
    resume_text = "Contact: +91 9876543210"

    result = extract_resume_details(resume_text)

    assert result["phone"] == "+91 9876543210"


def test_extract_phone_with_separators():
    resume_text = "Contact: 987-654-3210"

    result = extract_resume_details(resume_text)

    assert result["phone"] == "987-654-3210"


def test_missing_phone():
    resume_text = "Email: candidate@gmail.com"

    result = extract_resume_details(resume_text)

    assert result["phone"] == "Not found"


def test_empty_resume_text():
    result = extract_resume_details("")

    assert result["email"] == "Not found"
    assert result["phone"] == "Not found"
    assert result["skills"] == []


def test_resume_with_no_matching_skills():
    resume_text = "Experienced accountant with financial management knowledge"

    result = extract_resume_details(resume_text)

    assert result["skills"] == []


def test_resume_with_special_characters():
    resume_text = "Python!!! Flask@@@ Django###"

    result = extract_resume_details(resume_text)

    assert "Python" in result["skills"]
    assert "Flask" in result["skills"]
    assert "Django" in result["skills"]


def test_extract_email_with_subdomain():
    resume_text = "Email: candidate@mail.example.com"

    result = extract_resume_details(resume_text)

    assert result["email"] == "candidate@mail.example.com"


def test_extract_email_with_plus_symbol():
    resume_text = "Email: candidate+jobs@gmail.com"

    result = extract_resume_details(resume_text)

    assert result["email"] == "candidate+jobs@gmail.com"


def test_missing_email():
    resume_text = "Phone: 9876543210"

    result = extract_resume_details(resume_text)

    assert result["email"] == "Not found"


def test_unknown_skill_not_extracted():
    resume_text = "Experienced with Kubernetes and Redis"

    result = extract_resume_details(resume_text)

    assert "Kubernetes" not in result["skills"]
    assert "Redis" not in result["skills"]


def test_partial_skill_name_not_matched():
    resume_text = "PythonDeveloper"

    result = extract_resume_details(resume_text)

    assert "Python" not in result["skills"]


def test_upload_without_file():
    client = app.test_client()

    response = client.post("/upload-resume")

    assert response.status_code == 200
    assert b"No file was uploaded." in response.data


def test_upload_empty_filename():
    client = app.test_client()

    response = client.post(
        "/upload-resume",
        data={
            "resume": (io.BytesIO(b""), "")
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 200
    assert b"Please choose a PDF file." in response.data


def test_upload_non_pdf_file():
    client = app.test_client()

    response = client.post(
        "/upload-resume",
        data={
            "resume": (io.BytesIO(b"sample text"), "resume.txt")
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 400
    assert b"Please upload a PDF file." in response.data

def test_upload_corrupted_pdf(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    client = app.test_client()

    response = client.post(
        "/upload-resume",
        data={
            "resume": (io.BytesIO(b"This is not a PDF"), "corrupted.pdf")
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 400
    assert b"Could not read this PDF" in response.data
    assert list((tmp_path / "uploads").iterdir()) == []


def test_upload_empty_pdf(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    pdf_buffer = io.BytesIO()
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    writer.write(pdf_buffer)
    pdf_buffer.seek(0)

    client = app.test_client()

    response = client.post(
        "/upload-resume",
        data={
            "resume": (pdf_buffer, "empty.pdf")
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 400
    assert b"No extractable text found" in response.data
    assert list((tmp_path / "uploads").iterdir()) == []


def test_successful_resume_upload(monkeypatch):
    class FakePage:
        def extract_text(self):
            return "Email: candidate@gmail.com\nPhone: +91 9876543210\nSkills: Python Flask MySQL"

    class FakeReader:
        def __init__(self, file_path):
            self.pages = [FakePage()]

    class FakeCursor:
        def execute(self, query, values):
            self.query = query
            self.values = values

        def close(self):
            pass

    class FakeConnection:
        def cursor(self):
            self.fake_cursor = FakeCursor()
            return self.fake_cursor

        def commit(self):
            self.committed = True

        def close(self):
            pass

    fake_connection = FakeConnection()

    monkeypatch.setattr("app.PdfReader", FakeReader)
    monkeypatch.setattr(
        "app.get_db_connection",
        lambda: fake_connection
    )

    client = app.test_client()

    response = client.post(
        "/upload-resume",
        data={
            "resume": (io.BytesIO(b"fake pdf content"), "resume.pdf")
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 200
    assert b"candidate@gmail.com" in response.data

    assert "INSERT INTO resumes" in fake_connection.fake_cursor.query

    values = fake_connection.fake_cursor.values

    assert values[0] == "resume.pdf"
    assert values[1] == "candidate@gmail.com"
    assert values[2] == "+91 9876543210"

    assert values[3] == "Python,Flask,MySQL"

    assert "candidate@gmail.com" in values[4]
    assert "Python" in values[4]

    assert fake_connection.fake_cursor.query.count("%s") == 5
    assert fake_connection.committed is True


def test_upload_database_connection_failure(monkeypatch, tmp_path):
    class FakePage:
        def extract_text(self):
            return "Email: candidate@gmail.com\nPhone: +91 9876543210\nSkills: Python Flask MySQL"

    class FakeReader:
        def __init__(self, file_path):
            self.pages = [FakePage()]

    def raise_database_error():
        raise Exception("Database connection failed")

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("app.PdfReader", FakeReader)
    monkeypatch.setattr("app.get_db_connection", raise_database_error)

    client = app.test_client()

    response = client.post(
        "/upload-resume",
        data={"resume": (io.BytesIO(b"fake pdf content"), "resume.pdf")},
        content_type="multipart/form-data"
    )

    assert response.status_code == 500
    assert b"Could not save resume details" in response.data
    assert not (tmp_path / "uploads" / "resume.pdf").exists()

def test_upload_database_insert_failure(monkeypatch, tmp_path):
    class FakePage:
        def extract_text(self):
            return "Email: candidate@gmail.com\nPhone: +91 9876543210\nSkills: Python Flask MySQL"

    class FakeReader:
        def __init__(self, file_path):
            self.pages = [FakePage()]

    class FakeCursor:
        def execute(self, query, values):
            raise Exception("Database insertion failed")

        def close(self):
            pass

    class FakeConnection:
        def cursor(self):
            return FakeCursor()

        def commit(self):
            pass

        def close(self):
            pass

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("app.PdfReader", FakeReader)
    monkeypatch.setattr(
        "app.get_db_connection",
        lambda: FakeConnection()
    )

    client = app.test_client()

    response = client.post(
        "/upload-resume",
        data={"resume": (io.BytesIO(b"fake pdf content"), "resume.pdf")},
        content_type="multipart/form-data"
    )

    assert response.status_code == 500
    assert b"Could not save resume details" in response.data
    assert not (tmp_path / "uploads" / "resume.pdf").exists()

# JOB MATCHER TESTS

def test_job_matcher_page_loads(monkeypatch):
    class FakeCursor:
        def __init__(self):
            self.results = [
                [(1, "resume.pdf", "Python,Flask")],
                [(1, "Google", "Python Developer", "Python Flask SQL")]
            ]

        def execute(self, query, values=None):
            pass

        def fetchall(self):
            return self.results.pop(0)

        def close(self):
            pass

    class FakeConnection:
        def cursor(self):
            return FakeCursor()

        def close(self):
            pass

    monkeypatch.setattr(
        "app.get_db_connection",
        lambda: FakeConnection()
    )

    captured = {}

    def fake_render_template(template, **context):
        captured.update(context)
        return "Job Matcher page"

    monkeypatch.setattr("app.render_template", fake_render_template)

    client = app.test_client()
    response = client.get("/job-matcher")

    assert response.status_code == 200
    assert b"Job Matcher page" in response.data
    assert len(captured["resumes"]) == 1
    assert len(captured["applications"]) == 1
    assert captured["match_score"] == 0
    assert captured["matched_skills"] == []
    assert captured["missing_skills"] == []
    assert captured["job_skills"] == []


def test_job_matcher_successful_skill_matching(monkeypatch):
    class FakeCursor:
        def execute(self, query, values=None):
            self.query = query

        def fetchall(self):
            if "FROM resumes ORDER BY" in self.query:
                return [(1, "resume.pdf", "Python,Flask,MySQL")]

            if "FROM applications ORDER BY" in self.query:
                return [(1, "Google", "Python Developer", "Python Flask SQL")]

            return []

        def fetchone(self):
            if "FROM resumes WHERE" in self.query:
                return (1, "resume.pdf", "Python,Flask,MySQL")

            if "FROM applications WHERE" in self.query:
                return (1, "Google", "Python Developer", "Python Flask SQL")

            return None

        def close(self):
            pass

    class FakeConnection:
        def cursor(self):
            return FakeCursor()

        def close(self):
            pass

    monkeypatch.setattr(
        "app.get_db_connection",
        lambda: FakeConnection()
    )

    captured = {}

    def fake_render_template(template, **context):
        captured.update(context)
        return "Job Matcher results"

    monkeypatch.setattr("app.render_template", fake_render_template)

    client = app.test_client()

    response = client.post(
        "/job-matcher",
        data={
            "resume_id": "1",
            "application_id": "1"
        }
    )

    assert response.status_code == 200
    assert captured["job_skills"] == ["Python", "SQL", "Flask"]
    assert captured["matched_skills"] == ["Python", "Flask"]
    assert captured["missing_skills"] == ["SQL"]
    assert captured["match_score"] == 67


def test_job_matcher_no_matching_skills(monkeypatch):
    class MockCursor:
        def execute(self, query, params=None):
            self.last_query =  query


        def fetchall(self):
            if "FROM resumes" in self.last_query:
                return [(1, "resume.pdf", "Java,C++")]
            return [(1, "ABC Company", "Python Developer", "Python Flask SQL")]

        def fetchone(self):
            return (1, "resume.pdf", "Java,C++") if "FROM resumes" in self.last_query else (1, "ABC Company", "Python Developer", "Python Flask SQL")

        def close(self):
            pass

    class MockConnection:
        def cursor(self):
            return MockCursor()

        def close(self):
            pass

    monkeypatch.setattr("app.get_db_connection", lambda: MockConnection())

    captured = {}

    def mock_render_template(template, **kwargs):
        captured.update(kwargs)
        return "Rendered"

    monkeypatch.setattr("app.render_template", mock_render_template)

    from app import app

    with app.test_client() as client:
        client.post(
            "/job-matcher",
            data={"resume_id": "1", "application_id": "1"}
        )

    assert captured["match_score"] == 0
    assert captured["matched_skills"] == []
    assert captured["missing_skills"] == ["Python", "SQL", "Flask"]


def test_job_matcher_partial_skill_matching(monkeypatch):
    class MockCursor:
        def execute(self, query, params=None):
            self.last_query = query

        def fetchall(self):
            if "FROM resumes" in self.last_query:
                return [(1, "resume.pdf", "Python,Flask")]
            return [(1, "ABC Company", "Python Developer", "Python Flask SQL")]

        def fetchone(self):
            if "FROM resumes" in self.last_query:
                return (1, "resume.pdf", "Python,Flask")
            return (1, "ABC Company", "Python Developer", "Python Flask SQL")

        def close(self):
            pass

    class MockConnection:
        def cursor(self):
            return MockCursor()

        def close(self):
            pass

    monkeypatch.setattr("app.get_db_connection", lambda: MockConnection())

    captured = {}

    def mock_render_template(template, **kwargs):
        captured.update(kwargs)
        return "Rendered"

    monkeypatch.setattr("app.render_template", mock_render_template)

    from app import app

    with app.test_client() as client:
        client.post(
            "/job-matcher",
            data={"resume_id": "1", "application_id": "1"}
        )

    assert captured["matched_skills"] == ["Python", "Flask"]
    assert captured["missing_skills"] == ["SQL"]
    assert captured["match_score"] == 67


def test_job_matcher_empty_job_description(monkeypatch):
    class MockCursor:
        def execute(self, query, params=None):
            self.last_query = query

        def fetchall(self):
            if "FROM resumes" in self.last_query:
                return [(1, "resume.pdf", "Python,Flask")]
            return [(1, "ABC Company", "Python Developer", "")]

        def fetchone(self):
            if "FROM resumes" in self.last_query:
                return (1, "resume.pdf", "Python,Flask")
            return (1, "ABC Company", "Python Developer", "")

        def close(self):
            pass

    class MockConnection:
        def cursor(self):
            return MockCursor()

        def close(self):
            pass

    monkeypatch.setattr("app.get_db_connection", lambda: MockConnection())

    captured = {}

    def mock_render_template(template, **kwargs):
        captured.update(kwargs)
        return "Rendered"

    monkeypatch.setattr("app.render_template", mock_render_template)

    from app import app

    with app.test_client() as client:
        client.post(
            "/job-matcher",
            data={"resume_id": "1", "application_id": "1"}
        )

    assert captured["job_skills"] == []
    assert captured["matched_skills"] == []
    assert captured["missing_skills"] == []
    assert captured["match_score"] == 0


def test_job_matcher_empty_resume_skills(monkeypatch):
    class MockCursor:
        def execute(self, query, params=None):
            self.last_query = query

        def fetchall(self):
            if "FROM resumes" in self.last_query:
                return [(1, "resume.pdf", "")]
            return [(1, "ABC Company", "Python Developer", "Python Flask SQL")]

        def fetchone(self):
            if "FROM resumes" in self.last_query:
                return (1, "resume.pdf", "")
            return (1, "ABC Company", "Python Developer", "Python Flask SQL")

        def close(self):
            pass

    class MockConnection:
        def cursor(self):
            return MockCursor()

        def close(self):
            pass

    monkeypatch.setattr("app.get_db_connection", lambda: MockConnection())

    captured = {}

    def mock_render_template(template, **kwargs):
        captured.update(kwargs)
        return "Rendered"

    monkeypatch.setattr("app.render_template", mock_render_template)

    from app import app

    with app.test_client() as client:
        client.post(
            "/job-matcher",
            data={"resume_id": "1", "application_id": "1"}
        )

    assert captured["matched_skills"] == []
    assert captured["missing_skills"] == ["Python", "SQL", "Flask"]
    assert captured["match_score"] == 0

def test_job_matcher_invalid_resume_id(monkeypatch):
    class MockCursor:
        def execute(self, query, params=None):
            self.last_query = query

        def fetchall(self):
            if "FROM resumes" in self.last_query:
                return [(1, "resume.pdf", "Python,Flask")]
            return [(1, "ABC Company", "Python Developer", "Python Flask SQL")]

        def fetchone(self):
            return None

        def close(self):
            pass

    class MockConnection:
        def cursor(self):
            return MockCursor()

        def close(self):
            pass

    monkeypatch.setattr("app.get_db_connection", lambda: MockConnection())

    captured = {}

    def mock_render_template(template, **kwargs):
        captured.update(kwargs)
        return "Rendered"

    monkeypatch.setattr("app.render_template", mock_render_template)

    from app import app

    with app.test_client() as client:
        response = client.post(
            "/job-matcher",
            data={"resume_id": "999", "application_id": "1"}
        )

    assert response.status_code == 200
    assert captured["selected_resume"] is None
    assert captured["match_score"] == 0
    assert captured["matched_skills"] == []
    assert captured["missing_skills"] == []


def test_job_matcher_invalid_application_id(monkeypatch):
    class MockCursor:
        def execute(self, query, params=None):
            self.last_query = query

        def fetchall(self):
            if "FROM resumes" in self.last_query:
                return [(1, "resume.pdf", "Python,Flask")]
            return [(1, "ABC Company", "Python Developer", "Python Flask SQL")]

        def fetchone(self):
            if "FROM resumes" in self.last_query:
                return (1, "resume.pdf", "Python,Flask")
            return None

        def close(self):
            pass

    class MockConnection:
        def cursor(self):
            return MockCursor()

        def close(self):
            pass

    monkeypatch.setattr("app.get_db_connection", lambda: MockConnection())

    captured = {}

    def mock_render_template(template, **kwargs):
        captured.update(kwargs)
        return "Rendered"

    monkeypatch.setattr("app.render_template", mock_render_template)

    from app import app

    with app.test_client() as client:
        response = client.post(
            "/job-matcher",
            data={"resume_id": "1", "application_id": "999"}
        )

    assert response.status_code == 200
    assert captured["selected_resume"] is not None
    assert captured["selected_application"] is None
    assert captured["match_score"] == 0
    assert captured["matched_skills"] == []
    assert captured["missing_skills"] == []


def test_job_matcher_resume_skills_with_whitespace(monkeypatch):
    class MockCursor:
        def execute(self, query, params=None):
            self.last_query = query

        def fetchall(self):
            if "FROM resumes" in self.last_query:
                return [(1, "resume.pdf", " Python , Flask , MySQL ")]
            return [(1, "ABC Company", "Python Developer", "Python Flask MySQL")]

        def fetchone(self):
            if "FROM resumes" in self.last_query:
                return (1, "resume.pdf", " Python , Flask , MySQL ")
            return (1, "ABC Company", "Python Developer", "Python Flask MySQL")

        def close(self):
            pass

    class MockConnection:
        def cursor(self):
            return MockCursor()

        def close(self):
            pass

    monkeypatch.setattr("app.get_db_connection", lambda: MockConnection())

    captured = {}

    def mock_render_template(template, **kwargs):
        captured.update(kwargs)
        return "Rendered"

    monkeypatch.setattr("app.render_template", mock_render_template)

    from app import app

    with app.test_client() as client:
        client.post(
            "/job-matcher",
            data={"resume_id": "1", "application_id": "1"}
        )

    assert captured["matched_skills"] == ["Python", "Flask", "MySQL"]
    assert captured["missing_skills"] == []
    assert captured["match_score"] == 100


def test_job_matcher_case_insensitive_matching(monkeypatch):
    class MockCursor:
        def execute(self, query, params=None):
            self.last_query = query

        def fetchall(self):
            if "FROM resumes" in self.last_query:
                return [(1, "resume.pdf", "python,FLASK,mysql")]
            return [(1, "ABC Company", "Python Developer", "Python Flask MySQL")]

        def fetchone(self):
            if "FROM resumes" in self.last_query:
                return (1, "resume.pdf", "python,FLASK,mysql")
            return (1, "ABC Company", "Python Developer", "Python Flask MySQL")

        def close(self):
            pass

    class MockConnection:
        def cursor(self):
            return MockCursor()

        def close(self):
            pass

    monkeypatch.setattr("app.get_db_connection", lambda: MockConnection())

    captured = {}

    def mock_render_template(template, **kwargs):
        captured.update(kwargs)
        return "Rendered"

    monkeypatch.setattr("app.render_template", mock_render_template)

    from app import app

    with app.test_client() as client:
        client.post(
            "/job-matcher",
            data={"resume_id": "1", "application_id": "1"}
        )

    assert captured["matched_skills"] == ["Python", "Flask", "MySQL"]
    assert captured["missing_skills"] == []
    assert captured["match_score"] == 100


def test_job_matcher_no_recognized_job_skills(monkeypatch):
    class MockCursor:
        def execute(self, query, params=None):
            self.last_query = query

        def fetchall(self):
            if "FROM resumes" in self.last_query:
                return [(1, "resume.pdf", "Python,Flask")]
            return [(1, "ABC Company", "Designer", "Looking for a creative and motivated designer")]

        def fetchone(self):
            if "FROM resumes" in self.last_query:
                return (1, "resume.pdf", "Python,Flask")
            return (1, "ABC Company", "Designer", "Looking for a creative and motivated designer")

        def close(self):
            pass

    class MockConnection:
        def cursor(self):
            return MockCursor()

        def close(self):
            pass

    monkeypatch.setattr("app.get_db_connection", lambda: MockConnection())

    captured = {}

    def mock_render_template(template, **kwargs):
        captured.update(kwargs)
        return "Rendered"

    monkeypatch.setattr("app.render_template", mock_render_template)

    from app import app

    with app.test_client() as client:
        client.post(
            "/job-matcher",
            data={"resume_id": "1", "application_id": "1"}
        )

    assert captured["job_skills"] == []
    assert captured["matched_skills"] == []
    assert captured["missing_skills"] == []
    assert captured["match_score"] == 0


def test_job_matcher_database_connection_failure(monkeypatch):
    def mock_db_connection():
        raise Exception("Database connection failed")

    monkeypatch.setattr("app.get_db_connection", mock_db_connection)

    from app import app

    app.config["PROPAGATE_EXCEPTIONS"] = False

    with app.test_client() as client:
        response = client.get("/job-matcher")

    assert response.status_code == 500









