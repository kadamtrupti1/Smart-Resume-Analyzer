
# Smart Resume Analyzer

### 2nd Year B.Tech Computer Science & Engineering (Data Science) — Semester Project-I

**R. C. Patel Institute of Technology, Shirpur**

---

## Project Overview

Smart Resume Analyzer is a web-based application developed to help students and job seekers analyze their resumes and understand how well their skills match a particular Job Description (JD).

The application uses rule-based processing and keyword matching to extract resume information, calculate a resume score, identify matched and missing skills, and provide suggestions for improvement.

The project is developed using Python, Flask, MySQL, HTML, CSS and JavaScript.

---

## Project Objectives

- Extract useful information from PDF and DOCX resumes.
- Analyze resume content using predefined rules.
- Compare resume skills with job description requirements.
- Identify matched and missing skills.
- Calculate a resume score based on predefined categories.
- Provide suggestions to improve resume quality.
- Maintain user accounts and analysis history.

---

## Key Implemented Features

| Feature | Description |
|---|---|
| Resume Upload | Supports PDF and DOCX resume uploads |
| Resume Parsing | Extracts text and relevant information from resumes |
| Section Detection | Identifies sections such as Skills, Education, Projects and Experience |
| Job Description Matching | Compares resume skills with job requirements |
| Matched Skills | Displays skills found in both resume and job description |
| Missing Skills | Identifies required skills not found in the resume |
| Resume Scoring | Calculates a score using predefined rules |
| Skill Analysis | Analyzes skills and identifies improvement areas |
| User Authentication | Provides registration and login functionality |
| Analysis History | Stores previous analysis results in MySQL |

---

## Partially Implemented Features

Some additional features have been developed in the user interface or are available in a basic form. They still require further improvement and integration.

| Feature | Current Status |
|---|---|
| Explain My Score | Basic score information is available; detailed explanations can be improved |
| Skill Gap Radar | Skill comparison visualization and integration can be further improved |
| Resume Health Levels | Resume level presentation can be enhanced |
| Resume Doctor | Provides rule-based suggestions; accepting a fix does not directly edit the uploaded resume |
| Before vs After Comparison | Basic suggestion comparison; complete resume-level improvement is not implemented |
| Score Animation | Frontend displayed score changes after accepting suggestions; backend analysis is not recalculated |
| Demo Mode | Further development and verification required |
| Settings Page | Profile and preference functionality can be further improved |

**Note:** These features are under development and may be enhanced in future updates. Their presence in the interface does not mean that every feature is fully integrated.

---

## How the Application Works

### 1. Resume Upload

The user uploads a resume in PDF or DOCX format.

### 2. Text Extraction

- PDF files are processed using pdfplumber and PyPDF2.
- DOCX files are processed using python-docx.

### 3. Resume Parsing

The extracted text is processed to identify relevant information such as contact details, skills, education, projects and experience.

### 4. Job Description Matching

The application compares the skills identified in the resume with the skills required in the job description.

### 5. Skill Gap Identification

The application displays matched and missing skills to help users understand the difference between their existing skills and job requirements.

### 6. Resume Scoring

A predefined rule-based scoring mechanism evaluates different aspects of the resume.

### 7. Result Storage

Analysis results are stored in the MySQL database for future reference through the history section.

---

## Skill Matching Logic

The application uses predefined skill keywords to identify technical skills in resumes and job descriptions.

The matching process follows these steps:

1. Extract text from the uploaded resume.
2. Identify skills present in the resume.
3. Identify skills required in the job description.
4. Compare both skill sets.
5. Display matched and missing skills.

**Match Percentage Formula:**

Match Percentage = (Matched Skills / Total JD Skills) × 100

The matching process is based on predefined keywords and rules. It does not use a trained AI or Machine Learning model.

---

## Resume Scoring

The application uses predefined rules to evaluate resume content and generate a score.

The scoring logic considers aspects such as:

- Resume formatting
- Keyword presence
- Resume structure
- Content completeness
- Job description relevance

The score is intended to provide a basic indication of resume quality and should not be treated as an official ATS score.

---

## Resume Doctor

Resume Doctor provides rule-based suggestions to help users identify areas for improvement.

Current functionality:

1. Displays suggested improvements.
2. Shows basic Before/After suggestion cards.
3. Allows users to accept suggestions in the interface.
4. Updates the displayed frontend score.

**Important Limitation:**

Accepting a suggestion does not directly modify the uploaded resume file or perform a new backend analysis. Users must manually apply relevant suggestions to their original resume.

---

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | HTML5, CSS3, JavaScript |
| Backend | Python, Flask |
| Database | MySQL |
| PDF Processing | pdfplumber, PyPDF2 |
| DOCX Processing | python-docx |
| Analysis | Rule-based keyword matching |
| Database Connectivity | mysql-connector-python |

---

## Database

The project uses MySQL to store application data.

The database is named:

`resume_analyzer`

It is used for storing user account information and resume analysis history.

Database setup is performed using the provided SQL script and database configuration.

---

## Project Folder Structure

The project contains the following major components:

- `app.py` — Main Flask application.
- `database.py` — Database connectivity and related operations.
- `db_config.example.py` — Example database configuration.
- `database connectivity.sql` — Database setup script.
- `requirements.txt` — Python dependencies.
- `templates/` — HTML templates.
- `static/` — CSS, JavaScript and other frontend assets.
- `parser/` — Resume text extraction and parsing.
- `analyzer/` — Resume scoring and skill analysis modules.
- `uploads/` — Uploaded resume storage.

*Note: The exact files and folders may vary depending on the final project version.*

---

## Installation and Setup

### Prerequisites

- Windows 10 or later
- Python 3.x
- MySQL Server 8.0
- Visual Studio Code (recommended)
- Web browser

### Step 1: Extract the Project

Extract the project ZIP file and open the project folder in Visual Studio Code.

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 3: Activate the Environment

```bash
venv\Scripts\activate
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Configure the Database

1. Start the MySQL Server.
2. Open the provided `database connectivity.sql` file.
3. Execute the SQL script.
4. Copy `db_config.example.py` and create `db_config.py`.
5. Enter your local MySQL connection details in `db_config.py`.

Do not upload actual database passwords or secret keys to GitHub.

### Step 6: Run the Application

```bash
python app.py
```

### Step 7: Open the Application

Open the following address in your browser:

```text
http://127.0.0.1:5000
```

Register or log in to use the application.

---

## Current Limitations

- The application uses rule-based keyword matching rather than a trained AI/ML model.
- Resume Doctor suggestions do not directly edit uploaded resume files.
- Accepting Resume Doctor suggestions does not trigger a new backend resume analysis.
- Some additional interface features require further development and testing.
- Resume analysis depends on the quality and text readability of the uploaded document.

---

## Future Scope

The following improvements may be considered in future versions:

1. Complete integration of score explanation and visualization features.
2. Improved Resume Doctor suggestions and actual resume editing.
3. Automatic recalculation after applying resume improvements.
4. Enhanced demo mode.
5. Improved user settings and profile management.
6. Support for additional resume file formats.
7. More advanced resume analysis techniques.
8. Improved reporting and export functionality.

---

## Project Team

**Project Title:** Smart Resume Analyzer  
**Project Type:** Academic Project — Semester Project-I  
**Course:** B.Tech Computer Science & Engineering (Data Science)  
**Institute:** R. C. Patel Institute of Technology, Shirpur  
**Guide:** K. D. Deore

### Group Members

1. Trupti Dipak Kadam
2. Prerna Vijay Patil
3. Divya Satish Tamboli
4. Sumedha Mageshroa Deshmukh

---

## Conclusion

Smart Resume Analyzer is an academic web application designed to simplify basic resume analysis and job-description-based skill matching.

It combines resume parsing, rule-based scoring, skill gap identification, user authentication and analysis history in a single application.

The project provides a foundation for further improvements in resume analysis and career preparation tools.
