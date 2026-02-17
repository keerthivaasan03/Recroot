from app import app, db, Job, Application
from ai_agent import analyze_application
from datetime import datetime

with app.app_context():
    print("Starting AI Agent Verification...")
    
    # 1. Setup Data for Analysis
    job_data = {
        "title": "Senior Python Backend Engineer",
        "description": "We are looking for an expert in Python, Flask, and Database design. Minimum 5 years experience.",
        "short_description": "Python, Flask, SQL, 5+ years exp"
    }
    
    # Case A: Good Match
    app_data_good = {
        "full_name": "Alice Pythonista",
        "skills": "Python, Flask, PostgreSQL, Docker, Redis",
        "experience": "7 years of backend development using Python/Flask.",
        "cover_letter": "I have built scalable APIs."
    }
    resume_text_good = "Senior Python Developer with 7 years experience. Expert in Flask and SQL."

    print("\nAnalyzing Good Match Candidate...")
    analysis_good = analyze_application(job_data, app_data_good, resume_text_good)
    print(f"Status: {analysis_good.get('ai_status')}")
    print(f"Score: {analysis_good.get('match_score')}")
    print(f"Explanation: {analysis_good.get('ai_explanation')}")

    if analysis_good.get('match_score') > 50:
        print("PASS: Good candidate scored high.")
    else:
        print("FAIL: Good candidate scored low.")

    # Case B: Bad Match
    app_data_bad = {
        "full_name": "Bob Chef",
        "skills": "Cooking, Knife Skills, Menu Planning",
        "experience": "10 years as Head Chef.",
        "cover_letter": "I want to code now."
    }
    resume_text_bad = "Experienced Chef looking for career change."

    print("\nAnalyzing Bad Match Candidate...")
    # Using a dummy call to avoid wasting tokens or just rely on the logic
    # But let's test real call if API key works
    analysis_bad = analyze_application(job_data, app_data_bad, resume_text_bad)
    print(f"Status: {analysis_bad.get('ai_status')}")
    print(f"Score: {analysis_bad.get('match_score')}")
    print(f"Explanation: {analysis_bad.get('ai_explanation')}")

    if analysis_bad.get('match_score') < 50:
        print("PASS: Bad candidate scored low.")
    else:
        print("FAIL: Bad candidate scored high.")
