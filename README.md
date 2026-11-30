# AI-Powered Job Application Tracker

A Flask and MySQL web application for tracking job applications, extracting information from resumes, and matching resume skills against job descriptions.

## Features

- **Job Tracker:** Add, view, edit, delete, search, and filter job applications.
- **Resume Parser:** Upload PDF resumes, extract resume text and skills, and store resume details.
- **Job Matcher:** Compare resume skills with job-description skills and calculate a match percentage.
- **Database Storage:** Store job applications and resume details in MySQL.

## Tech Stack

- Python
- Flask
- MySQL
- HTML, CSS, Jinja
- PDF text extraction
- Regular-expression-based skill matching

## Database Schema

The project uses a MySQL database named `job_tracker_db` with two tables.

### 1. Applications Table

Stores job application details.

| Column | Data Type | Details |
|---|---|---|
| `id` | INT | Primary key, auto-increment |
| `company` | VARCHAR(100) | Required |
| `job_title` | VARCHAR(150) | Required |
| `job_location` | VARCHAR(100) | Optional |
| `job_url` | VARCHAR(500) | Optional |
| `job_description` | TEXT | Optional |
| `application_date` | DATE | Required |
| `status` | ENUM | Defaults to `Applied` |
| `notes` | TEXT | Optional |
| `created_at` | TIMESTAMP | Defaults to current timestamp |

**Application status values:**
- Applied
- Interview
- Offer
- Rejected
- Withdrawn

### 2. Resumes Table

Stores uploaded resume details and extracted information.

| Column | Data Type | Details |
|---|---|---|
| `id` | INT | Primary key, auto-increment |
| `filename` | VARCHAR(255) | Uploaded file name |
| `email` | VARCHAR(255) | Extracted email |
| `phone` | VARCHAR(50) | Extracted phone number |
| `skills` | TEXT | Extracted skills |
| `resume_text` | LONGTEXT | Extracted resume text |
| `uploaded_at` | TIMESTAMP | Defaults to current timestamp |

## Setup

### 1. Clone the repository

```bash
git clone <your-github-repository-url>
cd <your-project-folder>
```

### 2. Create and activate a virtual environment

```bash
py -m venv .venv
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
py -m pip install -r requirements.txt
```

### 4. Configure the MySQL database

Create a MySQL database named `job_tracker_db` and create the `applications` and `resumes` tables using the schema documented above.

### 5. Configure environment variables

Copy `.env.example` to `.env`:

```bash
copy .env.example .env
```

Open `.env` and enter your MySQL database details:

```dotenv
DB_HOST=your_database_host
DB_USER=your_database_user
DB_PASSWORD=your_database_password
DB_NAME=job_tracker_db
```

Do not upload your `.env` file to GitHub.

### 6. Run the application

```bash
py app.py
```

Open the local URL shown in the terminal.

## Project Status

The core job-tracking, resume-parsing, and job-matching workflows have been implemented and tested locally.

## Future Improvements

- Improve skill matching to recognize more skill variations and synonyms.
- Add more automated tests.
- Improve the results page and user interface.
