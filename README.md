# LearnGraph — Knowledge Graph-Based Academic Recommendation System

A student-project demo website inspired by the supplied dashboard and methodology diagrams. It includes registration/login, a student profile with academic-stream dropdowns, selectable skill checkboxes, career-goal options, course recommendations, a knowledge-graph visualization, a learning path, and feedback storage.

## Run on Windows using Command Prompt

1. Install Python 3.10 or newer from https://www.python.org/downloads/ and select **Add Python to PATH**.
2. Extract this ZIP file.
3. Open Command Prompt and change to this folder, for example:

   ```bat
   cd path\to\knowledge_graph_recommendation_system
   ```

4. Create a virtual environment (recommended):

   ```bat
   python -m venv venv
   venv\Scripts\activate
   ```

5. Install the dependency:

   ```bat
   pip install -r requirements.txt
   ```

6. Start the website:

   ```bat
   python app.py
   ```

7. Open http://127.0.0.1:8000 in your browser.
9. After saving My Profile, LearnGraph redirects to Recommendations so you can immediately check the refreshed results. Dynamic pages are sent with no-cache headers.
8. Select **Create account** to register, then log in with your email and password.

## Notes
- SQLite creates `recommendation.db` automatically on first run.
- Profile options include PCMB, PCS, PCMC, Diploma, Arts/Humanities, Commerce, School/Pre-university, Undergraduate, Engineering, Postgraduate and Other. Skills and career goals are selectable from lists.
- Course match percentages and graph data are illustrative demo values. They are not the result of a trained GCN model.
- The current recommendation list uses a small built-in sample catalogue. A production/academic version should connect the recommender to a verified dataset and a real Neo4j graph/GCN pipeline.
- For public deployment, set a strong `SECRET_KEY`, disable debug mode, and add production security controls.


## Knowledge graph update
The graph page now uses a central student node with surrounding academic, skill,
interest, career-goal, and course nodes. Relationship lines and labels are arranged
to resemble the supplied LearnGraph reference screenshot. The graph is generated
from the logged-in student's saved profile and the current rule-based course ranking.
It is a front-end SVG visualization; Neo4j and a trained GCN are not connected yet.

Run with:
1. `python -m venv venv`
2. `venv\\Scripts\\activate` (Windows CMD)
3. `pip install -r requirements.txt`
4. `python app.py`
5. Open `http://127.0.0.1:8000`


Recommendation logic: course ranking is rule-based and explainable. Career goal has the highest weight (40%), followed by interests (30%), skills (22%), and academic pathway (8%). It is not a trained GCN model. Update and save the profile to refresh the recommendations.


Profile update: Interests are now multi-select checkboxes. Choose multiple interests (including AI, Machine Learning, Data Science, Web Development, and more), then save the profile. Optional custom interests can be comma-separated. The values remain stored in the existing comma-separated SQLite field for compatibility.
