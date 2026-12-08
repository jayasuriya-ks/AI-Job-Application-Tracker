# AI-Powered Job Application Tracker

## Overview

The AI-Powered Job Application Tracker is a web-based application developed using Python, Flask, and MySQL to help users manage job applications, extract information from resumes, and identify skill matches between resumes and job descriptions.

The project consists of three main modules: Job Tracker, AI Resume Parser, and Job Matcher.

## Features

### 1. Job Tracker

- Add new job applications.
- View all saved applications.
- Edit existing application details.
- Delete job applications.
- Search applications.
- Filter applications based on status.
- Track application statuses:
  - Applied
  - Interview
  - Offer
  - Rejected
  - Withdrawn

### 2. AI Resume Parser

- Upload resumes in PDF format.
- Extract text from uploaded resumes.
- Identify email addresses and phone numbers.
- Extract technical skills using predefined skill keywords and regular expressions.
- Store extracted resume information in MySQL.
- Handle missing information and invalid PDF uploads.

### 3. Job Matcher

- Select an uploaded resume and a saved job application.
- Extract recognized skills from the job description.
- Compare resume skills against job requirements.
- Identify matched and missing skills.
- Calculate the skill match percentage.

### 4. Database Management

- Store job application details in MySQL.
- Store uploaded resume information and extracted details.
- Retrieve and update application and resume records.

## Technology Stack

| Category | Technology |
|----------|------------|
| Programming Language | Python |
| Backend Framework | Flask |
| Database | MySQL |
| Frontend | HTML, CSS, Jinja2 |
| Resume Processing | PDF Text Extraction |
| Skill Extraction | Regular Expressions |
| Testing | Pytest |
| Performance Measurement | Python timeit |

## Database Schema

**Database Name:** `job_tracker_db`

### 1. Applications Table

| Column | Type | Description |
|--------|------|-------------|
| id | INT | Unique application ID |
| company | VARCHAR(100) | Company name |
| job_title | VARCHAR(150) | Job title |
| job_location | VARCHAR(100) | Job location |
| job_url | VARCHAR(500) | Job posting URL |
| job_description | TEXT | Job description |
| application_date | DATE | Date of application |
| status | ENUM | Application status |
| notes | TEXT | Additional notes |
| created_at | TIMESTAMP | Record creation time |

### 2. Resumes Table

| Column | Type | Description |
|--------|------|-------------|
| id | INT | Unique resume ID |
| filename | VARCHAR(255) | Uploaded resume filename |
| email | VARCHAR(255) | Extracted email address |
| phone | VARCHAR(50) | Extracted phone number |
| skills | TEXT | Extracted technical skills |
| resume_text | LONGTEXT | Extracted resume content |
| uploaded_at | TIMESTAMP | Resume upload time |

## Setup and Installation

### Prerequisites

- Python 3.x
- MySQL Server
- Git

### 1. Clone Repository

```bash
git clone <your-github-repository-url>
cd <your-project-folder>
```

### 2. Create Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate Virtual Environment

**Windows:**

```bash
.venv\Scripts\activate
```

### 4. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Configure MySQL Database

Create the database:

```sql
CREATE DATABASE job_tracker_db;
```

Create the `applications` and `resumes` tables using the schema described above.

### 6. Configure Environment Variables

Create a `.env` file in the project root directory and add:

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=job_tracker_db
```

Replace the database credentials with your local MySQL configuration.

### 7. Run Application

```bash
python app.py
```

Open the application in your browser:

```text
http://127.0.0.1:5000/
```

## Usage

### Job Tracker

1. Open the application.
2. Add job application details.
3. View, edit, or delete applications.
4. Search and filter applications using their status.

### AI Resume Parser

1. Navigate to the Resume Parser section.
2. Upload a PDF resume.
3. Extract resume information and technical skills.
4. View the extracted details.

### Job Matcher

1. Navigate to the Job Matcher section.
2. Select an uploaded resume.
3. Select a job application.
4. View the matched skills, missing skills, and skill match percentage.

## Testing and Results

The project was tested using Pytest to verify functionality, input validation, error handling, and skill-matching logic.

### Test Results

| Metric | Result |
|--------|--------|
| Total Tests Passed | 38 |
| Test Failures | 0 |
| Overall Test Execution | 38 passed in 6.10 seconds |
| Resume Parser Statement Coverage | 100% |
| Job Matcher Statement Coverage | 100% |

### Performance Results

**Resume Parser**

| Metric | Result |
|--------|--------|
| Iterations | 1,000 |
| Total Execution Time | 0.2748 seconds |
| Average Parsing Time | 0.2748 ms |

*Measured for the resume text extraction function. PDF reading, file upload, and database operations are excluded.*

**Job Matcher**

| Metric | Result |
|--------|--------|
| Iterations | 1,000 |
| Total Execution Time | 1.3116 seconds |
| Average Request Time | 1.3116 ms |

*Measured using Flask's test client with mocked database responses. This is a local test benchmark, not production latency.*

## Future Improvements

- Expand the technical skill dictionary and support additional skill variations and synonyms.
- Improve resume parsing accuracy.
- Enhance the user interface and application experience.
- Add more test cases for additional edge conditions.
- Explore advanced job-matching techniques.

## Author

**Jayasuriya K S**

This project was developed to demonstrate skills in Python, Flask, MySQL, backend development, PDF processing, regular expressions, automated testing, and performance measurement.
