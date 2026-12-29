from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3, os, re

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key-for-production")
DB_PATH = os.path.join(os.path.dirname(__file__), "recommendation.db")

@app.after_request
def disable_dynamic_page_cache(response):
    # Profile edits should be reflected immediately on recommendations and graph pages.
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response

COURSES = [
    {"title":"Graph Neural Networks","description":"Learn graph neural networks, node embeddings and connected-data models.","tags":["Machine Learning","Graph Neural Networks","Python","Knowledge Graphs"],"match":0,"icon":"✣","color":"blue","goals":["AI Engineer","Machine Learning Engineer","Research Scientist","Data Scientist"],"interests":["Artificial Intelligence","AI","Machine Learning","Knowledge Graphs","Data Science"],"levels":["Undergraduate","Engineering","Postgraduate"]},
    {"title":"Python for Data Science","description":"Use Python, data analysis and visualization to solve practical problems.","tags":["Python","Data Analysis","Statistics","Data Science"],"match":0,"icon":"▤","color":"cyan","goals":["Data Scientist","Data Analyst","AI Engineer","Machine Learning Engineer"],"interests":["Data Science","Data Analysis","Artificial Intelligence","AI"],"levels":["School","PCMB","PCS","PCMC","Science","Diploma","Undergraduate","Engineering","Postgraduate"]},
    {"title":"Machine Learning Foundations","description":"Build and evaluate predictive models, from data preparation to model validation.","tags":["Machine Learning","Python","Statistics","Data Analysis"],"match":0,"icon":"▥","color":"orange","goals":["Data Scientist","AI Engineer","Machine Learning Engineer","Research Scientist"],"interests":["Machine Learning","Artificial Intelligence","AI","Data Science"],"levels":["PCMB","PCS","PCMC","Science","Diploma","Undergraduate","Engineering","Postgraduate"]},
    {"title":"Web Development with React and Flask","description":"Build responsive websites and connect them to Python backend services.","tags":["HTML / CSS","JavaScript","React.js","Flask","Python"],"match":0,"icon":"⌘","color":"purple","goals":["Web Developer","Full-Stack Developer","Software Engineer"],"interests":["Web Development","Software Development","Programming"],"levels":["School","Diploma","Undergraduate","Engineering"]},
    {"title":"SQL and Data Modeling","description":"Learn relational databases, SQL queries and practical data modeling.","tags":["SQL","Database","Data Analysis","Statistics"],"match":0,"icon":"▤","color":"cyan","goals":["Data Analyst","Database Administrator","Business Analyst","Data Scientist"],"interests":["Data Science","Data Analysis","Business Analytics"],"levels":["PCS","PCMC","Commerce","Diploma","Undergraduate","Engineering","Postgraduate"]},
    {"title":"Knowledge Graph Fundamentals with Neo4j","description":"Represent students, skills and courses as connected entities and relationships.","tags":["Neo4j","Knowledge Graphs","Python","Graph Neural Networks"],"match":0,"icon":"◈","color":"green","goals":["AI Engineer","Machine Learning Engineer","Research Scientist","Data Scientist"],"interests":["Knowledge Graphs","Artificial Intelligence","AI","Data Science"],"levels":["Undergraduate","Engineering","Postgraduate"]},
    {"title":"Cloud Computing Essentials","description":"Understand cloud platforms, deployment, storage and scalable applications.","tags":["Cloud Computing","Python","Networking","DevOps"],"match":0,"icon":"☁","color":"purple","goals":["Cloud Engineer","Software Engineer","Full-Stack Developer"],"interests":["Cloud Computing","Web Development","Software Development"],"levels":["Diploma","Undergraduate","Engineering","Postgraduate"]},
    {"title":"AI and Deep Learning Basics","description":"Explore neural networks, deep learning workflows and AI applications.","tags":["Artificial Intelligence","Deep Learning","Python","Machine Learning"],"match":0,"icon":"✧","color":"pink","goals":["AI Engineer","Machine Learning Engineer","Research Scientist","Data Scientist"],"interests":["Artificial Intelligence","AI","Deep Learning","Machine Learning"],"levels":["PCMB","PCMC","Science","Diploma","Undergraduate","Engineering","Postgraduate"]},
    {"title":"Data Visualization and Business Analytics","description":"Turn data into clear charts, reports and business insights.","tags":["Data Visualization","Data Analysis","Statistics","SQL"],"match":0,"icon":"▥","color":"orange","goals":["Data Analyst","Business Analyst","Data Scientist"],"interests":["Data Science","Data Analysis","Business Analytics","Commerce"],"levels":["PCS","Commerce","Diploma","Undergraduate","Postgraduate"]},
    {"title":"Cybersecurity Foundations","description":"Learn core security concepts, safe systems practices and threat awareness.","tags":["Networking","Linux","Python","Cybersecurity"],"match":0,"icon":"⬡","color":"blue","goals":["Cybersecurity Analyst","Software Engineer"],"interests":["Cybersecurity","Networks","Technology"],"levels":["School","Diploma","Undergraduate","Engineering"]},

    {"title":"HTML, CSS and JavaScript Foundations","description":"Start building websites with page structure, styling and browser interactivity.","tags":["HTML / CSS","JavaScript","Web Development","Programming"],"match":0,"icon":"⌘","color":"purple","goals":["Web Developer","Full-Stack Developer","Software Engineer"],"interests":["Web Development","Programming","Software Development"],"levels":["School","Arts / Humanities","Commerce","Diploma","Undergraduate","Engineering"]},
    {"title":"Programming Fundamentals with Python","description":"Learn variables, conditions, loops, functions and problem-solving from the beginning.","tags":["Python","Programming","Problem Solving"],"match":0,"icon":"⌘","color":"blue","goals":["Software Engineer","Web Developer","Data Scientist","AI Engineer","Machine Learning Engineer","Data Analyst"],"interests":["Programming","Technology","Artificial Intelligence","Data Science","Web Development"],"levels":["School","PCMB","PCS","PCMC","Science","Arts / Humanities","Commerce","Diploma","Undergraduate","Engineering"]},
    {"title":"Data Structures and Algorithms","description":"Build core programming skills for software development, interviews and problem-solving.","tags":["Programming","Java","Python","C / C++","Algorithms"],"match":0,"icon":"▥","color":"orange","goals":["Software Engineer","Full-Stack Developer","Web Developer","AI Engineer","Machine Learning Engineer"],"interests":["Programming","Software Development","Technology"],"levels":["Diploma","Undergraduate","Engineering","Postgraduate"]},
    {"title":"Bioinformatics and Biological Data Analysis","description":"Explore how programming and statistics are used to analyze biological and health data.","tags":["Python","Statistics","Data Analysis","Biology","Bioinformatics"],"match":0,"icon":"✚","color":"green","goals":["Research Scientist","Data Scientist","Pursue Higher Studies / Research"],"interests":["Biology","Healthcare","Bioinformatics","Research","Data Science"],"levels":["PCMB","Science","Undergraduate","Engineering","Postgraduate"]},
    {"title":"AI Applications in Healthcare","description":"Understand introductory AI methods for medical data, health prediction and decision support.","tags":["Artificial Intelligence","Python","Data Analysis","Healthcare"],"match":0,"icon":"✧","color":"pink","goals":["Research Scientist","AI Engineer","Data Scientist","Pursue Higher Studies / Research"],"interests":["Healthcare","Biology","Artificial Intelligence","AI","Research"],"levels":["PCMB","Science","Undergraduate","Engineering","Postgraduate"]},
    {"title":"Statistics and Data Literacy","description":"Learn data types, probability, basic statistics and how to interpret evidence.","tags":["Statistics","Data Analysis","Data Visualization"],"match":0,"icon":"▤","color":"cyan","goals":["Data Analyst","Data Scientist","Business Analyst","Research Scientist"],"interests":["Statistics","Data Science","Business Analytics","Research"],"levels":["School","PCMB","PCS","PCMC","Science","Arts / Humanities","Commerce","Diploma","Undergraduate","Postgraduate"]},
    {"title":"Digital Skills and Office Productivity","description":"Build practical computer, spreadsheet, presentation and online research skills.","tags":["Digital Literacy","Spreadsheets","Data Analysis","Communication"],"match":0,"icon":"▤","color":"cyan","goals":["Business Analyst","Data Analyst","Web Developer","Other"],"interests":["Technology","Business Analytics","Digital Skills"],"levels":["School","Arts / Humanities","Commerce","Other"]},
    {"title":"Cybersecurity and Networking Basics","description":"Learn networking fundamentals, operating-system concepts and safe computing practices.","tags":["Networking","Linux","Cybersecurity","Python"],"match":0,"icon":"⬡","color":"blue","goals":["Cybersecurity Analyst","Software Engineer","Cloud Engineer"],"interests":["Cybersecurity","Networks","Technology"],"levels":["School","Diploma","Undergraduate","Engineering"]},
    {"title":"Database Administration Fundamentals","description":"Learn database design, SQL, backups and reliable data management.","tags":["SQL","Database","Data Modeling"],"match":0,"icon":"▤","color":"cyan","goals":["Database Administrator","Data Analyst","Software Engineer","Business Analyst"],"interests":["Databases","Data Analysis","Technology","Business Analytics"],"levels":["PCS","PCMC","Commerce","Diploma","Undergraduate","Engineering","Postgraduate"]},
    {"title":"Cloud and Application Deployment","description":"Deploy web applications and understand cloud hosting, monitoring and scalability.","tags":["Cloud Computing","DevOps","Web Development","Python"],"match":0,"icon":"☁","color":"purple","goals":["Cloud Engineer","Full-Stack Developer","Software Engineer"],"interests":["Cloud Computing","Web Development","Software Development"],"levels":["Diploma","Undergraduate","Engineering","Postgraduate"]},
]

# Small synonym map helps match related words without pretending this is a trained model.
SYNONYMS = {
    "ai": {"artificial intelligence", "deep learning", "machine learning"},
    "artificial intelligence": {"ai", "deep learning", "machine learning"},
    "ml": {"machine learning"}, "machine learning": {"ml", "artificial intelligence", "deep learning"},
    "data scientist": {"data science", "data analysis", "machine learning"},
    "data science": {"data scientist", "data analysis", "statistics"},
    "web developer": {"web development", "react.js", "html / css", "javascript", "flask"},
    "web development": {"web developer", "react.js", "html / css", "javascript", "flask"},
    "full-stack developer": {"web development", "react.js", "flask", "javascript"},
    "knowledge graph": {"knowledge graphs", "neo4j", "graph neural networks"},
    "knowledge graphs": {"knowledge graph", "neo4j", "graph neural networks"},
    "data analyst": {"data analysis", "sql", "statistics", "data visualization"},
    "data analysis": {"data analyst", "data science", "sql", "statistics"},
}

def _norm(value):
    """Normalize profile text so equivalent labels match consistently."""
    value = (value or "").lower().strip()
    value = value.replace("&", " and ").replace("/", " ").replace("-", " ")
    value = re.sub(r"[^a-z0-9+ ]+", " ", value)
    return " ".join(value.split())


def _goal_key(value):
    value = _norm(value)
    for prefix in ("become a ", "become an ", "become ", "pursue "):
        if value.startswith(prefix):
            value = value[len(prefix):]
    aliases = {
        "ai engineer": "ai engineer", "artificial intelligence engineer": "ai engineer",
        "ml engineer": "machine learning engineer", "full stack developer": "full stack developer",
        "web developer": "web developer", "data scientist": "data scientist",
        "data analyst": "data analyst", "software engineer": "software engineer",
        "cloud engineer": "cloud engineer", "cybersecurity analyst": "cybersecurity analyst",
        "database administrator": "database administrator", "business analyst": "business analyst",
        "research scientist": "research scientist", "higher studies research": "higher studies research",
        "other": "other"
    }
    return aliases.get(value, value)


def _academic_key(value):
    value = _norm(value)
    # Check specific school streams before broad academic-level words.
    if "pcmb" in value: return "pcmb"
    if "pcmc" in value: return "pcmc"
    if "pcs" in value: return "pcs"
    if "diploma" in value: return "diploma"
    if "arts" in value or "humanities" in value: return "arts humanities"
    if "commerce" in value: return "commerce"
    if "school" in value or "pre university" in value: return "school"
    if "engineering" in value or "btech" in value or "be " in value: return "engineering"
    if "postgraduate" in value or "masters" in value: return "postgraduate"
    if "undergraduate" in value or "bachelor" in value: return "undergraduate"
    if "science" in value: return "science"
    return "other"


# Each course is scored against goal, interests, skills, and academic stage.
# This is an explainable rule-based recommender, not a trained machine-learning model.
def recommend_courses(user):
    skills = [x.strip() for x in (user.get("skills") or "").split(",") if x.strip()]
    interests = [x.strip() for x in (user.get("interests") or "").split(",") if x.strip()]
    goal = _goal_key(user.get("goal") or "")
    academic = _academic_key(user.get("academic") or "")

    aliases = {
        "ml": "machine learning", "ai": "artificial intelligence", "js": "javascript",
        "html css": "html css", "c c++": "c c++", "git github": "git github",
        "web developer": "web development", "full stack developer": "web development",
        "data scientist": "data science", "data analyst": "data analysis",
        "knowledge graph": "knowledge graphs", "neo 4j": "neo4j",
        "artificial intelligence": "artificial intelligence", "biology": "biology",
        "healthcare": "healthcare", "web development": "web development",
        "software development": "software development", "programming": "programming",
        "business analytics": "business analytics", "cloud computing": "cloud computing",
        "cyber security": "cybersecurity", "data visualization": "data visualization"
    }

    def canonical(value):
        key = _norm(value)
        return aliases.get(key, key)

    skill_keys = {canonical(x) for x in skills}
    interest_keys = {canonical(x) for x in interests}
    results = []
    for original in COURSES:
        course = dict(original)
        tag_keys = {canonical(x) for x in course.get("tags", [])}
        interest_keys_for_course = {canonical(x) for x in course.get("interests", [])}
        course_goals = {_goal_key(x) for x in course.get("goals", [])}
        course_levels = {_academic_key(x) for x in course.get("levels", [])}

        # Count only real overlaps, rather than expanding every term into broad synonyms.
        skill_matches = [x for x in skills if canonical(x) in tag_keys]
        interest_matches = [x for x in interests if canonical(x) in interest_keys_for_course or canonical(x) in tag_keys]
        goal_match = bool(goal and goal in course_goals)
        level_match = academic in course_levels or (academic in {"pcmb", "pcmc", "pcs"} and "science" in course_levels)

        skill_score = min(1.0, len(skill_matches) / max(1, min(3, len(skills)))) if skills else 0.0
        interest_score = min(1.0, len(interest_matches) / max(1, min(2, len(interests)))) if interests else 0.0
        goal_score = 1.0 if goal_match else 0.0
        academic_score = 1.0 if level_match else 0.0

        # Career goal leads the ranking, with skills/interests adding personalization.
        score = round(100 * (0.40 * goal_score + 0.30 * interest_score + 0.22 * skill_score + 0.08 * academic_score))
        course["match"] = min(98, score)
        reasons = []
        if goal_match: reasons.append("Directly supports your career goal")
        if skill_matches: reasons.append("Builds on your skills: " + ", ".join(skill_matches[:3]))
        if interest_matches: reasons.append("Matches your interests: " + ", ".join(interest_matches[:2]))
        if level_match: reasons.append("Suitable for your academic pathway")
        course["reason"] = " · ".join(reasons) if reasons else "A supplementary course; consider it after your main goal-related topics."
        course["matched_tags"] = [tag for tag in course.get("tags", []) if canonical(tag) in skill_keys or canonical(tag) in interest_keys][:4]
        course["goal_relevant"] = goal_match
        results.append(course)

    # Prefer relevant recommendations and avoid presenting a long list of unrelated courses.
    results.sort(key=lambda c: (c["match"], c["goal_relevant"], c["title"]), reverse=True)
    relevant = [course for course in results if course["match"] >= 18]
    if not relevant:
        # Sensible beginner fallback for incomplete profiles.
        relevant = [course for course in results if any(_norm(t) in {"programming", "python", "digital literacy"} for t in course.get("tags", []))]
    return relevant[:8]


def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL,
            academic TEXT DEFAULT 'Undergraduate', skills TEXT DEFAULT 'Python, SQL, Machine Learning',
            interests TEXT DEFAULT 'AI, Data Science, Web Development', goal TEXT DEFAULT 'Become a Data Scientist'
        )""")
        con.execute("""CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, course TEXT,
            rating TEXT, comment TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""")

def current_user():
    if "user_id" not in session:
        return None
    with db() as con:
        row = con.execute("SELECT * FROM users WHERE id=?", (session["user_id"],)).fetchone()
        return dict(row) if row else None

@app.route("/")
def index():
    if current_user():
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or len(password) < 6:
            flash("Enter your name, a valid email, and a password with at least 6 characters.", "error")
            return render_template("register.html")
        try:
            with db() as con:
                cur = con.execute("INSERT INTO users(name,email,password_hash) VALUES(?,?,?)",
                                  (name, email, generate_password_hash(password)))
                session["user_id"] = cur.lastrowid
            flash("Account created. Welcome to LearnGraph!", "success")
            return redirect(url_for("dashboard"))
        except sqlite3.IntegrityError:
            flash("That email already has an account. Please log in.", "error")
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        with db() as con:
            user = con.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["id"]
            return redirect(url_for("dashboard"))
        flash("Email or password is incorrect.", "error")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/dashboard")
def dashboard():
    user = current_user()
    if not user: return redirect(url_for("login"))
    with db() as con:
        feedback = con.execute("SELECT course,rating,comment,created_at FROM feedback WHERE user_id=? ORDER BY id DESC LIMIT 5", (user["id"],)).fetchall()
    return render_template("dashboard.html", user=user, courses=recommend_courses(user), feedback=feedback)

ACADEMIC_OPTIONS = [
    "School / Pre-university", "PCMB (Physics, Chemistry, Mathematics, Biology)",
    "PCS (Physics, Chemistry, Statistics)", "PCMC (Physics, Chemistry, Mathematics, Computer Science)",
    "Science (Other combination)", "Diploma", "Arts / Humanities", "Commerce",
    "Undergraduate", "Engineering (BE / BTech)", "Postgraduate", "Other"
]

SKILL_OPTIONS = [
    "Python", "Machine Learning", "SQL", "Statistics", "Data Analysis",
    "Artificial Intelligence", "Deep Learning", "Data Science", "Java", "C / C++",
    "HTML / CSS", "JavaScript", "React.js", "Flask", "TensorFlow", "PyTorch",
    "Natural Language Processing", "Computer Vision", "Neo4j", "Knowledge Graphs",
    "Graph Neural Networks", "Data Visualization", "Cloud Computing", "Git / GitHub"
]

INTEREST_OPTIONS = [
    "AI", "Artificial Intelligence", "Machine Learning", "Deep Learning",
    "Data Science", "Data Analysis", "Mathematics & Statistics",
    "Web Development", "Software Development", "Programming",
    "Mobile App Development", "UI / UX Design", "Game Development",
    "Knowledge Graphs", "Graph Neural Networks", "Natural Language Processing",
    "Computer Vision", "Robotics", "Internet of Things (IoT)",
    "Cybersecurity", "Cloud Computing", "DevOps", "Database Management",
    "Business Analytics", "Finance & FinTech", "Healthcare & Bioinformatics",
    "Education Technology", "Research", "Networking", "Digital Marketing",
    "Other"
]

CAREER_GOALS = [
    "Become a Web Developer", "Become a Data Scientist", "Become an AI Engineer",
    "Become a Machine Learning Engineer", "Become a Data Analyst",
    "Become a Software Engineer", "Become a Full-Stack Developer",
    "Become a Cloud Engineer", "Become a Cybersecurity Analyst",
    "Become a Research Scientist", "Become a Database Administrator",
    "Become a Business Analyst", "Pursue Higher Studies / Research", "Other"
]

@app.route("/profile", methods=["GET", "POST"])
def profile():
    user = current_user()
    if not user: return redirect(url_for("login"))
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        academic = request.form.get("academic", "Other").strip()
        skills = ", ".join(request.form.getlist("skills"))
        selected_interests = request.form.getlist("interests")
        other_interests = request.form.get("other_interests", "").strip()
        # Keep selected interests as a comma-separated string for backward compatibility
        # with the existing SQLite schema and recommendation engine.
        if other_interests:
            selected_interests.extend([item.strip() for item in other_interests.split(",") if item.strip()])
        interests = ", ".join(dict.fromkeys(item for item in selected_interests if item))
        goal = request.form.get("goal", "Other").strip()
        with db() as con:
            con.execute("UPDATE users SET name=?,academic=?,skills=?,interests=?,goal=? WHERE id=?",
                        (name, academic, skills, interests, goal, user["id"]))
        flash("Your profile has been updated. Recommendations below use your latest saved profile.", "success")
        # Show the refreshed recommendations immediately after saving, rather than leaving
        # the user on the form where it may appear nothing changed.
        return redirect(url_for("recommendations"))
    selected_skills = [item.strip() for item in (user.get("skills") or "").split(",") if item.strip()]
    saved_interests = [item.strip() for item in (user.get("interests") or "").split(",") if item.strip()]
    selected_interests = [item for item in saved_interests if item in INTEREST_OPTIONS]
    other_saved_interests = [item for item in saved_interests if item not in INTEREST_OPTIONS]
    return render_template("profile.html", user=user, academic_options=ACADEMIC_OPTIONS,
                           skill_options=SKILL_OPTIONS, selected_skills=selected_skills,
                           interest_options=INTEREST_OPTIONS, selected_interests=selected_interests,
                           other_saved_interests=", ".join(other_saved_interests),
                           career_goals=CAREER_GOALS)

@app.route("/recommendations")
def recommendations():
    user = current_user()
    if not user: return redirect(url_for("login"))
    return render_template("recommendations.html", user=user, courses=recommend_courses(user))

@app.route("/graph")
def graph():
    user = current_user()
    if not user:
        return redirect(url_for("login"))

    courses = recommend_courses(user)
    skills = [x.strip() for x in (user.get("skills") or "").split(",") if x.strip()][:5]
    interests = [x.strip() for x in (user.get("interests") or "").split(",") if x.strip()][:4]

    # A balanced radial/clustered layout: the student is central, with profile
    # entities around them and course nodes grouped on the right, like the reference.
    nodes = []
    edges = []

    def add_node(node_id, label, kind, x, y, r=22):
        node = {"id": node_id, "label": label, "kind": kind, "x": x, "y": y, "r": r}
        nodes.append(node)
        return node

    student = add_node("student", user.get("name") or "Student", "student", 330, 300, 42)

    # Fixed positions keep the graph readable rather than creating a dense grid.
    academic = add_node("academic", user.get("academic") or "Academic background", "profile", 155, 165, 25)
    goal = add_node("goal", user.get("goal") or "Career goal", "goal", 160, 430, 26)

    skill_slots = [(470, 105), (610, 165), (620, 270), (520, 485), (390, 510)]
    skill_nodes = []
    for i, skill in enumerate(skills):
        skill_nodes.append(add_node(f"skill{i}", skill, "skill", *skill_slots[i], 23))

    interest_slots = [(470, 245), (620, 365), (440, 405), (680, 465)]
    interest_nodes = []
    for i, interest in enumerate(interests):
        interest_nodes.append(add_node(f"interest{i}", interest, "interest", *interest_slots[i], 23))

    course_slots = [(785, 145), (800, 235), (800, 325), (785, 415), (745, 505)]
    course_nodes = []
    for i, course in enumerate(courses[:5]):
        course_nodes.append(add_node(f"course{i}", course["title"], "course", *course_slots[i], 25))

    def connect(source, target, label, show_label=False):
        # Draw each line from circle edge to circle edge, not center to center.
        dx, dy = target["x"] - source["x"], target["y"] - source["y"]
        distance = max((dx * dx + dy * dy) ** 0.5, 1)
        x1 = source["x"] + dx / distance * (source["r"] + 2)
        y1 = source["y"] + dy / distance * (source["r"] + 2)
        x2 = target["x"] - dx / distance * (target["r"] + 2)
        y2 = target["y"] - dy / distance * (target["r"] + 2)
        # Nudge relationship labels away from the line and keep them short.
        lx, ly = (x1 + x2) / 2, (y1 + y2) / 2 - 7
        edges.append({
            "source": source["id"], "target": target["id"], "label": label,
            "x1": round(x1, 1), "y1": round(y1, 1),
            "x2": round(x2, 1), "y2": round(y2, 1),
            "lx": round(lx, 1), "ly": round(ly, 1),
            "show_label": show_label
        })

    connect(student, academic, "has_academic_background", True)
    connect(student, goal, "has_goal", True)
    for i, node in enumerate(skill_nodes):
        connect(student, node, "has_skill", i < 2)
    for i, node in enumerate(interest_nodes):
        connect(student, node, "interested_in", i < 2)
    for i, node in enumerate(course_nodes):
        connect(student, node, "recommended", i == 0)

    # Add only a few meaningful secondary links to show graph relationships
    # without covering the visualization in crossing lines.
    for i, course_node in enumerate(course_nodes):
        course = courses[i]
        course_tags = {_norm(tag) for tag in course.get("tags", [])}
        for skill_node, skill in zip(skill_nodes, skills):
            if _norm(skill) in course_tags:
                connect(skill_node, course_node, "supports_skill", False)
                break
        if interest_nodes:
            course_interests = {_norm(item) for item in course.get("interests", [])}
            for interest_node, interest in zip(interest_nodes, interests):
                if _norm(interest) in course_interests:
                    connect(interest_node, course_node, "related_to", False)
                    break

    return render_template("graph.html", user=user, nodes=nodes, edges=edges, courses=courses)

@app.route("/learning-path")
def learning_path():
    user = current_user()
    if not user: return redirect(url_for("login"))
    return render_template("learning_path.html", user=user)

@app.route("/feedback", methods=["GET", "POST"])
def feedback_page():
    user = current_user()
    if not user: return redirect(url_for("login"))
    if request.method == "POST":
        course = request.form.get("course", "General feedback")
        rating = request.form.get("rating", "Useful")
        comment = request.form.get("comment", "").strip()
        with db() as con:
            con.execute("INSERT INTO feedback(user_id,course,rating,comment) VALUES(?,?,?,?)",
                        (user["id"], course, rating, comment))
        flash("Thank you! Your feedback has been saved.", "success")
        return redirect(url_for("feedback_page"))
    with db() as con:
        entries = con.execute("SELECT course,rating,comment,created_at FROM feedback WHERE user_id=? ORDER BY id DESC", (user["id"],)).fetchall()
    return render_template("feedback.html", user=user, courses=COURSES, entries=entries)

if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="127.0.0.1", port=8000)
