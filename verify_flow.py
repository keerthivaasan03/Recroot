from app import app, db, User, Recruiter, Candidate, Job, Application
from datetime import datetime
import os

with app.app_context():
    print("Starting Detailed Verification...")
    
    # 1. Setup Test Data
    recruiter_user = User.query.filter_by(email="flow_recruiter@example.com").first()
    if not recruiter_user:
        recruiter_user = User(email="flow_recruiter@example.com", role="recruiter", is_verified=True)
        recruiter_user.set_password("password")
        db.session.add(recruiter_user)
        db.session.commit()
        
        recruiter_profile = Recruiter(user_id=recruiter_user.id, name="Flow Recruiter", company_name="Flow Corp")
        db.session.add(recruiter_profile)
        db.session.commit()
    else:
        recruiter_profile = recruiter_user.recruiter_profile

    candidate_user = User.query.filter_by(email="flow_candidate@example.com").first()
    if not candidate_user:
        candidate_user = User(email="flow_candidate@example.com", role="candidate", is_verified=True)
        candidate_user.set_password("password")
        db.session.add(candidate_user)
        db.session.commit()
        
        candidate_profile = Candidate(
            user_id=candidate_user.id, 
            name="Flow Candidate",
            phone="9998887777"
        )
        db.session.add(candidate_profile)
        db.session.commit()
    else:
        candidate_profile = candidate_user.candidate_profile

    # 2. Test Job Posting
    job_title = f"Flow Engineer {datetime.now().strftime('%H%M%S')}"
    job = Job(
        recruiter_id=recruiter_profile.id,
        job_title=job_title,
        job_description="Flow Job Desc",
        short_description="Flow Job Short",
        location="Remote",
        job_type="Full-time",
        interview_datetime="Soon",
        num_candidates=1
    )
    db.session.add(job)
    db.session.commit()
    print(f"Job Posted: {job.job_title}")

    # 3. Test Application Submission (Simulating Form Data)
    print("Simulating Application Submission...")
    try:
        # Create a dummy resume file path
        resume_path = os.path.join(app.config['UPLOAD_FOLDER'], f"dummy_resume_{job.id}.pdf")
        with open(resume_path, 'w') as f:
            f.write("Dummy PDF content")

        application = Application(
            job_id=job.id,
            candidate_id=candidate_profile.id,
            full_name="Flow Candidate",
            email="flow_candidate@example.com",
            phone="9998887777",
            resume_path=resume_path,
            experience="5 Years Python",
            skills="Python, Flask, SQL",
            cover_letter="I love this flow.",
            status='Pending'
        )
        db.session.add(application)
        db.session.commit()
        
        print(f"Application Created: ID {application.id}")
        print(f"Stored Data: Skills='{application.skills}', Resume='{application.resume_path}'")
        
    except Exception as e:
        print(f"Application Failed: {e}")

    # 4. Verify Application
    saved_app = Application.query.get(application.id)
    if saved_app and saved_app.skills == "Python, Flask, SQL":
        print("Verification SUCCESS: Application data stored correctly.")
    else:
        print("Verification FAILED: Data mismatch.")
