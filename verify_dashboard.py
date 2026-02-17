from app import app, db, User, Recruiter, Candidate, Job, Application
from datetime import datetime

with app.app_context():
    print("Starting Verification...")
    
    # 1. Setup Test Data
    # Ensure we have a recruiter
    recruiter_user = User.query.filter_by(email="test_recruiter@example.com").first()
    if not recruiter_user:
        recruiter_user = User(email="test_recruiter@example.com", role="recruiter", is_verified=True)
        recruiter_user.set_password("password")
        db.session.add(recruiter_user)
        db.session.commit()
        
        recruiter_profile = Recruiter(user_id=recruiter_user.id, name="Test Recruiter", company_name="Tech Corp")
        db.session.add(recruiter_profile)
        db.session.commit()
    else:
        recruiter_profile = getattr(recruiter_user, 'recruiter_profile', None)
        if not recruiter_profile:
             recruiter_profile = Recruiter(user_id=recruiter_user.id, name="Test Recruiter", company_name="Tech Corp")
             db.session.add(recruiter_profile)
             db.session.commit()

    # Ensure we have a candidate
    candidate_user = User.query.filter_by(email="test_candidate@example.com").first()
    if not candidate_user:
        candidate_user = User(email="test_candidate@example.com", role="candidate", is_verified=True)
        candidate_user.set_password("password")
        db.session.add(candidate_user)
        db.session.commit()
        
        candidate_profile = Candidate(user_id=candidate_user.id, name="Test Candidate")
        db.session.add(candidate_profile)
        db.session.commit()
    else:
        candidate_profile = getattr(candidate_user, 'candidate_profile', None)
        if not candidate_profile:
             candidate_profile = Candidate(user_id=candidate_user.id, name="Test Candidate")
             db.session.add(candidate_profile)
             db.session.commit()

    print(f"Recruiter: {recruiter_profile.name}, Candidate: {candidate_profile.name}")

    # 2. Test Job Posting
    job_title = f"Software Engineer {datetime.now().strftime('%H%M%S')}"
    job = Job(
        recruiter_id=recruiter_profile.id,
        job_title=job_title,
        job_description="Develop amazing things.",
        short_description="Great role.",
        location="Remote",
        job_type="Full-time",
        interview_datetime="2024-12-01 10:00 AM",
        num_candidates=2
    )
    db.session.add(job)
    db.session.commit()
    print(f"Job Posted: {job.job_title} (ID: {job.id})")

    # 3. Test Application
    # Check if already applied (shouldn't be, as it's a new job)
    existing_app = Application.query.filter_by(job_id=job.id, candidate_id=candidate_profile.id).first()
    if existing_app:
        print("Application already exists (unexpected for new job).")
    else:
        app_obj = Application(job_id=job.id, candidate_id=candidate_profile.id)
        db.session.add(app_obj)
        db.session.commit()
        print(f"Applied for job ID {job.id}. Application ID: {app_obj.id}, Status: {app_obj.status}")

    # 4. Verify Application Persisted
    saved_app = Application.query.get(app_obj.id)
    if saved_app and saved_app.status == 'Pending':
        print("Verification SUCCESS: Application saved correctly.")
    else:
        print("Verification FAILED: Application not found or wrong status.")
