CREATE DATABASE IF NOT EXISTS resume_analyzer;

USE resume_analyzer;

-- 1. Users Table (Authentication & User Profiles)
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    target_role VARCHAR(100) DEFAULT 'Data Analyst',
    experience_level VARCHAR(50) DEFAULT 'Student/Fresher',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Resumes Table (Linked to User)
CREATE TABLE IF NOT EXISTS resumes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NULL,
    file_name VARCHAR(255) NOT NULL,
    candidate_name VARCHAR(100),
    email VARCHAR(150),
    phone VARCHAR(30),
    upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

-- 3. Analysis Results Table
CREATE TABLE IF NOT EXISTS analysis_results (
    id INT AUTO_INCREMENT PRIMARY KEY,
    resume_id INT NOT NULL,
    resume_score INT,
    job_match_percentage DECIMAL(5,2),
    matched_skills TEXT,
    missing_skills TEXT,
    strong_areas TEXT,
    weak_areas TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (resume_id) REFERENCES resumes(id) ON DELETE CASCADE
);

-- Helpful verification queries
SHOW TABLES;

SELECT * FROM users;
SELECT * FROM resumes;
SELECT * FROM analysis_results;

-- Join Query to inspect user resumes with scores
SELECT
    u.id AS user_id,
    u.name AS user_name,
    u.email AS user_email,
    r.id AS resume_id,
    r.file_name,
    r.candidate_name,
    a.resume_score,
    a.job_match_percentage,
    a.matched_skills,
    a.missing_skills
FROM resumes r
LEFT JOIN users u ON r.user_id = u.id
LEFT JOIN analysis_results a ON r.id = a.resume_id;