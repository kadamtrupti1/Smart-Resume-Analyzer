import os
import json
import sys
import re
from datetime import timedelta
from functools import wraps

from flask import (
    Flask,
    render_template,
    request,
    jsonify,
    session,
    redirect,
    url_for
)
from werkzeug.utils import secure_filename
from werkzeug.security import check_password_hash, generate_password_hash

# Project root
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Project modules
from parser.resume_parser import parse_resume
from analyzer.keyword_matcher import match_resume_with_jd
from analyzer.resume_scorer import calculate_score
from analyzer.skill_analyzer import (
    compute_radar_scores,
    get_strong_and_weak_areas
)
from utils.helpers import allowed_file, file_size_ok
from database import (
    get_db_connection,
    init_db,
    get_user_by_email,
    get_user_by_id,
    create_user,
    update_user_profile,
    update_user_password
)


# ============================================================
# FLASK CONFIGURATION & DATABASE INITIALIZATION
# ============================================================

app = Flask(__name__)
app.secret_key = os.environ.get(
    "SECRET_KEY",
    "smart-resume-analyzer-secure-jwt-key-btech-2024"
)
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(days=7)

UPLOAD_FOLDER = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "uploads"
)
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

# Ensure tables and schema are initialized on startup
try:
    init_db()
except Exception as _e:
    print(f"[STARTUP NOTICE] init_db warning: {_e}")


# ============================================================
# AUTHENTICATION DECORATOR & HELPERS
# ============================================================

def login_required(f):
    """Decorator to enforce user authentication on endpoints."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            # If AJAX / JSON request
            if (
                request.is_json
                or request.path.startswith("/api/")
                or request.path in ["/analyze", "/history"]
            ):
                return jsonify({
                    "error": "Authentication required. Please sign in.",
                    "login_required": True
                }), 401
            return redirect(url_for("login", auth_required=1))
        return f(*args, **kwargs)
    return decorated_function


# ============================================================
# AUTHENTICATION WEB ROUTES
# ============================================================

@app.route("/login", methods=["GET", "POST"])
def login():
    """Render the login/registration page or handle form submit."""
    if "user_id" in session:
        return redirect(url_for("index"))

    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        remember = bool(request.form.get("remember_me"))

        if not email or not password:
            return render_template(
                "login.html",
                error="Please enter both email and password."
            )

        user = get_user_by_email(email)
        if not user or not check_password_hash(user["password_hash"], password):
            return render_template(
                "login.html",
                error="Invalid email or password."
            )

        # Establish session
        session.clear()
        session["user_id"] = user["id"]
        session["user_name"] = user["name"]
        session["user_email"] = user["email"]
        session["user_role"] = user.get("target_role", "Data Analyst")
        session["user_exp"] = user.get("experience_level", "Student/Fresher")

        if remember:
            session.permanent = True

        return redirect(url_for("index"))

    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    """Render register tab or handle user registration."""
    if "user_id" in session:
        return redirect(url_for("index"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        confirm_pwd = request.form.get("confirm_password", "")
        role = request.form.get("target_role", "Data Analyst")
        exp = request.form.get("experience_level", "Student/Fresher")

        if not name or not email or not password:
            return render_template(
                "login.html",
                error="All fields are required.",
                tab="register"
            )

        if len(password) < 6:
            return render_template(
                "login.html",
                error="Password must be at least 6 characters.",
                tab="register"
            )

        if password != confirm_pwd:
            return render_template(
                "login.html",
                error="Passwords do not match.",
                tab="register"
            )

        existing = get_user_by_email(email)
        if existing:
            return render_template(
                "login.html",
                error="An account with this email already exists.",
                tab="register"
            )

        pwd_hash = generate_password_hash(password)
        new_id = create_user(name, email, pwd_hash, role, exp)

        # Log user in
        session.clear()
        session["user_id"] = new_id
        session["user_name"] = name
        session["user_email"] = email
        session["user_role"] = role
        session["user_exp"] = exp
        session.permanent = True

        return redirect(url_for("index"))

    return render_template("login.html", tab="register")


@app.route("/logout")
def logout():
    """Clear session and log the user out."""
    session.clear()
    return redirect(url_for("login", logout=1))


# ============================================================
# AUTHENTICATION JSON API ENDPOINTS
# ============================================================

@app.route("/api/auth/login", methods=["POST"])
def api_login():
    """API endpoint for asynchronous user login."""
    data = request.get_json(silent=True) or request.form
    email = data.get("email", "").strip()
    password = data.get("password", "")
    remember = bool(data.get("remember_me"))

    if not email or not password:
        return jsonify({
            "success": False,
            "error": "Email and password are required."
        }), 400

    try:
        user = get_user_by_email(email)
        if not user or not check_password_hash(user["password_hash"], password):
            return jsonify({
                "success": False,
                "error": "Invalid email or password."
            }), 401

        session.clear()
        session["user_id"] = user["id"]
        session["user_name"] = user["name"]
        session["user_email"] = user["email"]
        session["user_role"] = user.get("target_role", "Data Analyst")
        session["user_exp"] = user.get("experience_level", "Student/Fresher")

        if remember:
            session.permanent = True

        return jsonify({
            "success": True,
            "message": "Login successful",
            "redirect": url_for("index"),
            "user": {
                "id": user["id"],
                "name": user["name"],
                "email": user["email"],
                "target_role": user.get("target_role", "Data Analyst"),
                "experience_level": user.get("experience_level", "Student/Fresher")
            }
        })
    except Exception as e:
        print(f"[AUTH ERROR] Login error: {e}")
        return jsonify({
            "success": False,
            "error": "An error occurred while verifying credentials."
        }), 500


@app.route("/api/auth/register", methods=["POST"])
def api_register():
    """API endpoint for asynchronous user registration."""
    data = request.get_json(silent=True) or request.form
    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")
    role = data.get("target_role", "Data Analyst")
    exp = data.get("experience_level", "Student/Fresher")

    if not name or not email or not password:
        return jsonify({
            "success": False,
            "error": "Name, email, and password are required."
        }), 400

    if not re.match(r"^[^@]+@[^@]+\.[^@]+$", email):
        return jsonify({
            "success": False,
            "error": "Please enter a valid email address."
        }), 400

    if len(password) < 6:
        return jsonify({
            "success": False,
            "error": "Password must be at least 6 characters long."
        }), 400

    try:
        existing = get_user_by_email(email)
        if existing:
            return jsonify({
                "success": False,
                "error": "An account with this email address already exists."
            }), 409

        pwd_hash = generate_password_hash(password)
        user_id = create_user(name, email, pwd_hash, role, exp)

        session.clear()
        session["user_id"] = user_id
        session["user_name"] = name
        session["user_email"] = email
        session["user_role"] = role
        session["user_exp"] = exp
        session.permanent = True

        return jsonify({
            "success": True,
            "message": "Account created successfully",
            "redirect": url_for("index"),
            "user": {
                "id": user_id,
                "name": name,
                "email": email,
                "target_role": role,
                "experience_level": exp
            }
        })
    except Exception as e:
        print(f"[AUTH ERROR] Registration error: {e}")
        return jsonify({
            "success": False,
            "error": "An error occurred while creating your account."
        }), 500


@app.route("/api/auth/me", methods=["GET"])
def api_me():
    """Return currently authenticated user information."""
    if "user_id" not in session:
        return jsonify({
            "authenticated": False,
            "user": None
        })

    user = get_user_by_id(session["user_id"])
    if not user:
        session.clear()
        return jsonify({
            "authenticated": False,
            "user": None
        })

    return jsonify({
        "authenticated": True,
        "user": {
            "id": user["id"],
            "name": user["name"],
            "email": user["email"],
            "target_role": user.get("target_role", "Data Analyst"),
            "experience_level": user.get("experience_level", "Student/Fresher")
        }
    })


@app.route("/api/auth/update-profile", methods=["POST"])
@login_required
def api_update_profile():
    """Update profile preferences for the logged-in user."""
    data = request.get_json(silent=True) or request.form
    name = data.get("name", session.get("user_name", "")).strip()
    role = data.get("target_role", session.get("user_role", "Data Analyst"))
    exp = data.get("experience_level", session.get("user_exp", "Student/Fresher"))

    if not name:
        return jsonify({
            "success": False,
            "error": "Name cannot be empty."
        }), 400

    try:
        user_id = session["user_id"]
        update_user_profile(user_id, name, role, exp)

        session["user_name"] = name
        session["user_role"] = role
        session["user_exp"] = exp

        return jsonify({
            "success": True,
            "message": "Profile updated successfully.",
            "user": {
                "id": user_id,
                "name": name,
                "target_role": role,
                "experience_level": exp
            }
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Failed to update profile: {str(e)}"
        }), 500


@app.route("/api/auth/logout", methods=["POST", "GET"])
def api_logout():
    """API endpoint to log out user."""
    session.clear()
    return jsonify({
        "success": True,
        "message": "Logged out successfully",
        "redirect": url_for("login")
    })


# ============================================================
# HOME & DASHBOARD
# ============================================================

@app.route("/")
def index():
    """Primary application view; requires authenticated session."""
    if "user_id" not in session:
        return redirect(url_for("login"))

    user = get_user_by_id(session["user_id"])
    return render_template(
        "index.html",
        current_user=user or {
            "name": session.get("user_name", "Candidate"),
            "email": session.get("user_email", ""),
            "target_role": session.get("user_role", "Data Analyst"),
            "experience_level": session.get("user_exp", "Student/Fresher")
        }
    )



# ============================================================
# ANALYZE RESUME
# ============================================================

@app.route("/analyze", methods=["POST"])
@login_required
def analyze():

    if "resume" not in request.files:
        return jsonify({
            "error": "No resume file uploaded."
        }), 400

    file = request.files["resume"]

    jd_text = request.form.get(
        "job_description",
        ""
    ).strip()

    if file.filename == "":
        return jsonify({
            "error": "No file selected."
        }), 400

    # Validate extension
    if not allowed_file(file.filename):
        return jsonify({
            "error": "Invalid file type. Please upload PDF or DOCX."
        }), 400

    # Secure filename
    filename = secure_filename(file.filename)

    file_path = os.path.join(
        app.config["UPLOAD_FOLDER"],
        filename
    )

    # Save uploaded resume
    file.save(file_path)

    # Check file size
    if not file_size_ok(file_path):

        os.remove(file_path)

        return jsonify({
            "error": "File size exceeds 5MB limit."
        }), 400

    db = None
    cursor = None

    try:

        # ====================================================
        # STEP 1 - PARSE RESUME
        # ====================================================

        parsed = parse_resume(file_path)

        if "error" in parsed:

            if os.path.exists(file_path):
                os.remove(file_path)

            return jsonify({
                "error": parsed["error"]
            }), 400


        # ====================================================
     
        # STEP 2 - JOB DESCRIPTION MATCHING
        # ====================================================

        jd_match = match_resume_with_jd(
            parsed["raw_text"],
            jd_text
        )
        
        print("DEBUG - JD provided:", jd_match.get("jd_provided"))
        print("DEBUG - Resume text length:", len(parsed["raw_text"]))
        print("DEBUG - Resume skills:", jd_match.get("resume_skills"))
        print("DEBUG - JD text length:", len(jd_text or ""))
        print("DEBUG - JD skills:", jd_match.get("jd_skills"))
        print("DEBUG - Matched skills:", jd_match.get("matched_skills"))
        print("DEBUG - Missing skills:", jd_match.get("missing_skills"))

        # ====================================================
        # STEP 3 - RESUME SCORE
        # ====================================================

        scores = calculate_score(
            parsed,
            jd_match
        )


        # ====================================================
        # STEP 4 - SKILL RADAR
        # ====================================================

        resume_skills_set = set(
            jd_match.get("resume_skills", [])
        )

        jd_skills_set = set(
            jd_match.get("jd_skills", [])
        )

        radar_data = compute_radar_scores(
            resume_skills_set,
            jd_skills_set
            if jd_match.get("jd_provided")
            else None
        )


        # ====================================================
        # STEP 5 - STRONG / WEAK AREAS
        # ====================================================

        strong_areas, weak_areas = get_strong_and_weak_areas(
            radar_data["candidate_scores"],
            radar_data["labels"]
        )


        # ====================================================
        # STEP 6 - SAVE DATA INTO MYSQL
        # ====================================================

        db = get_db_connection()

        cursor = db.cursor()

        # -------------------------------
        # Save resume information
        # -------------------------------

        cursor.execute(
            """
            INSERT INTO resumes
            (
                file_name,
                candidate_name,
                email,
                phone,
                user_id
            )
            VALUES (%s, %s, %s, %s, %s)
            """,
            (
                filename,
                parsed.get("name", ""),
                parsed.get("email", ""),
                parsed.get("phone", ""),
                session.get("user_id")
            )
        )

        resume_id = cursor.lastrowid


        # -------------------------------
        # Save analysis result
        # -------------------------------

        cursor.execute(
            """
            INSERT INTO analysis_results
            (
                resume_id,
                resume_score,
                job_match_percentage,
                matched_skills,
                missing_skills,
                strong_areas,
                weak_areas
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (
                resume_id,

                scores.get(
                    "total_score",
                    0
                ),

                jd_match.get(
                    "match_percentage",
                    0
                ),

                json.dumps(
                    jd_match.get(
                        "matched_skills",
                        []
                    )
                ),

                json.dumps(
                    jd_match.get(
                        "missing_skills",
                        []
                    )
                ),

                json.dumps(
                    strong_areas
                ),

                json.dumps(
                    weak_areas
                )
            )
        )


        # Save changes
        db.commit()


        # ====================================================
        # STEP 7 - RESPONSE TO FRONTEND
        # ====================================================

        response = {

            "success": True,

            "database_id": resume_id,

            "candidate": {

                "name": parsed.get(
                    "name",
                    ""
                ),

                "email": parsed.get(
                    "email",
                    ""
                ),

                "phone": parsed.get(
                    "phone",
                    ""
                )
            },

            "sections_found": parsed.get(
                "sections_found",
                []
            ),

            "word_count": parsed.get(
                "word_count",
                0
            ),

            "scores": scores,

            "jd_match": jd_match,

            "radar": radar_data,

            "strong_areas": strong_areas,

            "weak_areas": weak_areas,

            "sections_preview": {

                section:
                text[:200] +
                ("..." if len(text) > 200 else "")

                for section, text
                in parsed.get(
                    "sections",
                    {}
                ).items()

                if text.strip()
            }
        }


        return jsonify(response)


    except Exception as e:

        print(
            f"[ERROR] Analysis failed: {e}"
        )

        import traceback

        traceback.print_exc()

        if db:
            try:
                db.rollback()
            except:
                pass

        return jsonify({
            "error": f"Analysis failed: {str(e)}"
        }), 500


    finally:

        if cursor:
            cursor.close()

        if db:
            db.close()


# ============================================================
# HISTORY
# ============================================================

@app.route("/history", methods=["GET"])
@login_required
def history():

    db = None
    cursor = None

    try:

        db = get_db_connection()

        cursor = db.cursor(
            dictionary=True
        )

        user_id = session.get("user_id")

        cursor.execute(
            """
            SELECT
                r.id,
                r.file_name,
                r.candidate_name,
                r.email,
                r.phone,
                r.upload_date,

                a.resume_score,
                a.job_match_percentage,
                a.matched_skills,
                a.missing_skills,
                a.strong_areas,
                a.weak_areas

            FROM resumes r

            LEFT JOIN analysis_results a
                ON r.id = a.resume_id

            WHERE r.user_id = %s OR r.user_id IS NULL

            ORDER BY r.upload_date DESC
            """,
            (user_id,)
        )

        results = cursor.fetchall()

        return jsonify({

            "success": True,

            "count": len(results),

            "history": results
        })


    except Exception as e:

        print(
            f"[ERROR] History failed: {e}"
        )

        return jsonify({

            "success": False,

            "error": str(e)

        }), 500


    finally:

        if cursor:
            cursor.close()

        if db:
            db.close()


# ============================================================
# HISTORY DETAIL
# ============================================================

@app.route(
    "/history/<int:resume_id>",
    methods=["GET"]
)
@login_required
def history_detail(resume_id):

    db = None
    cursor = None

    try:

        db = get_db_connection()

        cursor = db.cursor(
            dictionary=True
        )

        user_id = session.get("user_id")

        cursor.execute(
            """
            SELECT
                r.id,
                r.file_name,
                r.candidate_name,
                r.email,
                r.phone,
                r.upload_date,

                a.resume_score,
                a.job_match_percentage,
                a.matched_skills,
                a.missing_skills,
                a.strong_areas,
                a.weak_areas

            FROM resumes r

            LEFT JOIN analysis_results a
                ON r.id = a.resume_id

            WHERE r.id = %s AND (r.user_id = %s OR r.user_id IS NULL)
            """,
            (resume_id, user_id)
        )

        result = cursor.fetchone()

        if not result:

            return jsonify({

                "success": False,

                "error": "Resume not found"

            }), 404


        return jsonify({

            "success": True,

            "data": result

        })


    except Exception as e:

        print(
            f"[ERROR] History detail failed: {e}"
        )

        return jsonify({

            "success": False,

            "error": str(e)

        }), 500


    finally:

        if cursor:
            cursor.close()

        if db:
            db.close()


# ============================================================
# DATABASE HEALTH CHECK
# ============================================================

@app.route(
    "/health",
    methods=["GET"]
)
def health():

    db = None

    try:

        db = get_db_connection()

        db.close()

        db = None

        return jsonify({

            "status": "OK",

            "database": "Connected",

            "message":
                "Smart Resume Analyzer backend is running"
        })


    except Exception as e:

        if db:
            db.close()

        return jsonify({

            "status": "ERROR",

            "database": "Disconnected",

            "message": str(e)

        }), 500


# ============================================================
# DEMO
# ============================================================

@app.route(
    "/demo",
    methods=["GET"]
)
def demo():

    demo_response = {

        "success": True,

        "is_demo": True,

        "candidate": {

            "name":
                "Priya Sharma",

            "email":
                "priya.sharma@example.com",

            "phone":
                "+91-98765-43210"
        },

        "sections_found": [
            "education",
            "skills",
            "projects",
            "certifications"
        ],

        "word_count": 420,

        "scores": {

            "total_score": 68,

            "max_score": 100,

            "health_level": "Silver",

            "health_emoji": "🥈",

            "health_message":
                "Good resume with room for improvement."
        },

        "jd_match": {

            "jd_provided": True,

            "match_percentage": 55,

            "matched_skills": [
                "python",
                "sql",
                "excel",
                "statistics",
                "pandas",
                "numpy"
            ],

            "missing_skills": [
                "power bi",
                "tableau",
                "data visualization",
                "machine learning"
            ],

            "jd_skills": [
                "python",
                "sql",
                "excel",
                "power bi",
                "tableau",
                "data visualization",
                "machine learning",
                "pandas",
                "numpy",
                "statistics"
            ]
        },

        "radar": {

            "labels": [
                "Python",
                "SQL & Databases",
                "Machine Learning",
                "Data Visualization",
                "Statistics",
                "Tools & DevOps"
            ],

            "candidate_scores": [
                8, 6, 2, 2, 5, 6
            ],

            "required_scores": [
                9, 7, 6, 7, 6, 5
            ]
        },

        "strong_areas": [
            "Python",
            "SQL & Databases",
            "Tools & DevOps"
        ],

        "weak_areas": [
            "Machine Learning",
            "Data Visualization",
            "Statistics"
        ]
    }

    return jsonify(demo_response)


# ============================================================
# RUN APPLICATION
# ============================================================

if __name__ == "__main__":

    print("=" * 55)

    print(
        "  Smart Resume Analyzer - Flask Backend"
    )

    print(
        "  2nd Year B.Tech CSE-DS Academic Project"
    )

    print("=" * 55)

    print(
        f"  Upload folder: {UPLOAD_FOLDER}"
    )

    print(
        "  Open http://127.0.0.1:5000 in your browser"
    )

    print("=" * 55)

    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )