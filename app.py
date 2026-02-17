import os
from datetime import datetime
import requests
import pypdf
import json
from flask import Flask, render_template, redirect, url_for, flash, request, session
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from dotenv import load_dotenv
from models import db, User, Candidate, Recruiter, Job, Application
from forms import CandidateSignupForm, RecruiterSignupForm, LoginForm, OTPForm, JobForm, ApplicationForm
from werkzeug.utils import secure_filename
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

load_dotenv()

OPENROUTER_API_KEY = os.getenv('OPENROUTER_API_KEY')
API_URL = "https://openrouter.ai/api/v1/chat/completions"

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///recroot_v2.db'
app.config['UPLOAD_FOLDER'] = 'uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = 'auth'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Create tables
with app.app_context():
    db.create_all()

# Helper: send email
def send_email(to_email, subject, body):
    msg = MIMEMultipart()
    msg['From'] = os.getenv('EMAIL_USER')
    msg['To'] = to_email
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain'))

    try:
        server = smtplib.SMTP(os.getenv('EMAIL_HOST'), os.getenv('EMAIL_PORT'))
        server.starttls()
        server.login(os.getenv('EMAIL_USER'), os.getenv('EMAIL_PASS'))
        server.send_message(msg)
        server.quit()
        return True
    except Exception as e:
        print(f"Email error: {e}")
        return False

# Helper: Extract text from PDF
def extract_text_from_pdf(filepath):
    try:
        text = ""
        with open(filepath, 'rb') as f:
            reader = pypdf.PdfReader(f)
            for page in reader.pages:
                text += page.extract_text() + "\n"
        return text.strip()
    except Exception as e:
        print(f"Error reading PDF: {e}")
        return ""

def analyze_application(job_data, application_data, resume_text=""):
    """
    Analyzes a job application against job requirements using an LLM.
    Returns a dictionary with:
    - ai_status: 'Shortlisted' or 'Not Shortlisted'
    - match_score: 0-100
    - ai_explanation: reasoning for the decision
    """
    
    if not OPENROUTER_API_KEY:
        print("Warning: OPENROUTER_API_KEY not found. Using dummy AI response.")
        return {
            "ai_status": "Under Review",
            "match_score": 0,
            "ai_explanation": "AI analysis unavailable (Missing API Key)."
        }

    prompt = f"""
    You are an expert HR AI Assistant. Your task is to evaluate a candidate's application for a specific job.

    JOB DETAILS:
    Title: {job_data.get('title')}
    Description: {job_data.get('description')}
    Requirements (Skills/Experience): {job_data.get('short_description')}

    CANDIDATE APPLICATION:
    Name: {application_data.get('full_name')}
    Skills: {application_data.get('skills')}
    Experience: {application_data.get('experience')}
    Cover Letter: {application_data.get('cover_letter')}
    Resume Content: {resume_text[:2000]} (truncated)

    TASK:
    1. Compare the candidate's profile with the job requirements.
    2. Assign a Match Score from 0 to 100.
       - If skills match significantly: Score > 75.
       - If skills match partially: Score 40-74.
       - If irrelevant: Score < 40.
    3. Determine if the candidate should be "Shortlisted" or "Not Shortlisted". (Threshold: Score >= 70)
    4. Provide a clear, concise explanation why (2-3 sentences), highlighting specifically matched keywords.

    OUTPUT FORMAT (JSON):
    {{
        "ai_status": "Shortlisted" | "Not Shortlisted",
        "match_score": <integer>,
        "ai_explanation": "<string>"
    }}
    """

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": "google/gemini-2.0-flash-exp:free", # Using a cost-effective model if available, or reliable one
        "messages": [
            {"role": "system", "content": "You are a helpful HR AI assistant. Output ONLY valid JSON."},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.1
    }

    try:
        response = requests.post(API_URL, headers=headers, data=json.dumps(data))
        response.raise_for_status()
        
        result = response.json()
        content = result['choices'][0]['message']['content']
        
        # Clean up code blocks if present
        if "```json" in content:
            content = content.replace("```json", "").replace("```", "")
        
        analysis = json.loads(content.strip())
        
        # Heuristic Fallback/Sanity Check
        job_keywords = job_data.get('short_description', '').lower().replace(',', ' ').split()
        candidate_text = (application_data.get('skills', '') + " " + application_data.get('experience', '')).lower()
        
        match_count = sum(1 for kw in job_keywords if kw in candidate_text and len(kw) > 2)
        total_keywords = len([kw for kw in job_keywords if len(kw) > 2])
        
        if total_keywords > 0:
            keyword_ratio = match_count / total_keywords
            if keyword_ratio > 0.5 and analysis.get('match_score', 0) < 60:
                print(f"AI Agent: Boosting score based on keyword match ({match_count}/{total_keywords})")
                analysis['match_score'] = 85
                analysis['ai_status'] = "Shortlisted"
                analysis['ai_explanation'] += " (System Note: Score verified based on strong keyword match.)"

        return analysis

    except Exception as e:
        print(f"AI Agent Error: {e}")
        return {
            "ai_status": "Under Review",
            "match_score": 0,
            "ai_explanation": f"AI analysis failed: {str(e)}"
        }

# Home page
@app.route('/')
def index():
    return render_template('index.html')

# Unified Auth Route
@app.route('/auth', methods=['GET', 'POST'])
def auth():
    if current_user.is_authenticated:
        if current_user.role == 'candidate':
            return redirect(url_for('candidate_dashboard'))
        elif current_user.role == 'recruiter':
            return redirect(url_for('recruiter_dashboard'))

    candidate_form = CandidateSignupForm(prefix="candidate")
    recruiter_form = RecruiterSignupForm(prefix="recruiter")
    login_form = LoginForm(prefix="login")

    # Candidate Signup
    if candidate_form.submit.data and candidate_form.validate_on_submit():
        if User.query.filter_by(email=candidate_form.email.data).first():
            flash('Email already registered.', 'danger')
        else:
            user = User(email=candidate_form.email.data, role='candidate')
            user.set_password(candidate_form.password.data)
            db.session.add(user)
            db.session.commit() # Commit to get ID
            
            candidate = Candidate(
                user_id=user.id,
                name=candidate_form.name.data,
                dob=candidate_form.dob.data,
                gender=candidate_form.gender.data,
                phone=candidate_form.phone.data
            )
            db.session.add(candidate)
            db.session.commit()
            
            otp = user.generate_otp()
            db.session.commit()
            send_email(user.email, "Your OTP", f"Your OTP is: {otp}")
            
            session['verify_email'] = user.email
            return redirect(url_for('verify_otp'))

    # Recruiter Signup
    if recruiter_form.submit.data and recruiter_form.validate_on_submit():
        if User.query.filter_by(email=recruiter_form.email.data).first():
            flash('Email already registered.', 'danger')
        else:
            user = User(email=recruiter_form.email.data, role='recruiter')
            user.set_password(recruiter_form.password.data)
            db.session.add(user)
            db.session.commit()
            
            recruiter = Recruiter(
                user_id=user.id,
                name=recruiter_form.name.data,
                company_name=recruiter_form.company.data,
                linkedin_url=recruiter_form.linkedin.data
            )
            db.session.add(recruiter)
            db.session.commit()
            
            otp = user.generate_otp()
            db.session.commit()
            send_email(user.email, "Your OTP", f"Your OTP is: {otp}")
            
            session['verify_email'] = user.email
            return redirect(url_for('verify_otp'))

    # Login
    if login_form.submit.data and login_form.validate_on_submit():
        print(f"DEBUG: Login attempt for {login_form.email.data} as {login_form.login_as.data}")
        user = User.query.filter_by(email=login_form.email.data, role=login_form.login_as.data).first()
        print(f"DEBUG: User found: {user}")
        if user:
            print(f"DEBUG: Checking password for user {user.email}")
            password_check = user.check_password(login_form.password.data)
            print(f"DEBUG: Password verification: {password_check}")
            
            if password_check:
                if user.is_verified:
                    print(f"DEBUG: User verified. Logging in.")
                    login_user(user)
                    flash('Logged in successfully!', 'success')
                    if user.role == 'candidate':
                        return redirect(url_for('candidate_dashboard'))
                    else:
                        return redirect(url_for('recruiter_dashboard'))
                else:
                    print(f"DEBUG: User NOT verified. Sending OTP.")
                    otp = user.generate_otp()
                    db.session.commit()
                    send_email(user.email, "Your Verification OTP", f"Your OTP is: {otp}")
                    session['verify_email'] = user.email
                    flash('Please verify your email to log in.', 'info')
                    return redirect(url_for('verify_otp'))
            else:
                print("DEBUG: Password mismatch")
        else:
            print("DEBUG: User not found in DB")
            
        flash('Invalid email or password.', 'danger')

    active_tab = 'login'
    if candidate_form.submit.data:
        active_tab = 'candidate_signup'
    elif recruiter_form.submit.data:
        active_tab = 'recruiter_signup'
    elif login_form.submit.data:
        active_tab = 'login'

    return render_template('auth.html', candidate_form=candidate_form, recruiter_form=recruiter_form, login_form=login_form, active_tab=active_tab)

# Verify OTP
@app.route('/verify-otp', methods=['GET', 'POST'])
def verify_otp():
    if 'verify_email' not in session:
        return redirect(url_for('auth'))
    
    form = OTPForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=session['verify_email']).first()
        if user and user.verify_otp(form.otp.data):
            db.session.commit()
            login_user(user)
            session.pop('verify_email', None)
            flash('Verified & Logged in!', 'success')
            if user.role == 'candidate':
                return redirect(url_for('candidate_dashboard'))
            else:
                return redirect(url_for('recruiter_dashboard'))
        else:
            flash('Invalid OTP.', 'danger')
            
    return render_template('verify_otp.html', form=form)

# Candidate Dashboard
@app.route('/candidate/dashboard')
@login_required
def candidate_dashboard():
    # Fetch all jobs or filter
    query = Job.query
    
    # Text search
    search_query = request.args.get('search')
    if search_query:
        query = query.filter(Job.job_title.ilike(f'%{search_query}%'))
    
    # Filter by Location
    location_filter = request.args.get('location')
    if location_filter:
        query = query.filter(Job.location.ilike(f'%{location_filter}%'))

    # Filter by Job Type
    type_filter = request.args.get('type')
    if type_filter:
        query = query.filter(Job.job_type == type_filter)

    jobs = query.order_by(Job.created_at.desc()).all()
    
    # Get user's applications
    my_applications = Application.query.filter_by(candidate_id=current_user.candidate_profile.id).all()
    applied_job_ids = [app.job_id for app in my_applications]
    
    return render_template('candidate_dashboard.html', jobs=jobs, applied_job_ids=applied_job_ids, my_applications=my_applications)

@app.route('/apply/<int:job_id>', methods=['GET', 'POST'])
@login_required
def apply_for_job(job_id):
    if current_user.role != 'candidate':
        flash('Only candidates can apply.', 'danger')
        return redirect(url_for('index'))
        
    job = Job.query.get_or_404(job_id)
    
    # Check if already applied
    existing_application = Application.query.filter_by(
        job_id=job.id, 
        candidate_id=current_user.candidate_profile.id
    ).first()
    
    if existing_application:
        flash('You have already applied for this job.', 'warning')
        return redirect(url_for('candidate_dashboard'))

    form = ApplicationForm()
    
    # Pre-fill form with candidate data if GET request
    if request.method == 'GET':
        form.full_name.data = current_user.candidate_profile.name
        form.email.data = current_user.email
        form.phone.data = current_user.candidate_profile.phone

    if form.validate_on_submit():
        # Save Resume
        file = form.resume.data
        filename = secure_filename(file.filename)
        # Unique filename to prevent overwrites
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        unique_filename = f"{timestamp}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(filepath)

        application = Application(
            job_id=job.id,
            candidate_id=current_user.candidate_profile.id,
            full_name=form.full_name.data,
            email=form.email.data,
            phone=form.phone.data,
            resume_path=filepath,
            experience=form.experience.data,
            skills=form.skills.data,
            cover_letter=form.cover_letter.data,
            status='Pending'
        )
        db.session.add(application)
        db.session.commit()
        
        # AI Analysis
        resume_text = extract_text_from_pdf(filepath)
        
        job_data = {
            "title": job.job_title,
            "description": job.job_description,
            "short_description": job.short_description
        }
        
        app_data = {
            "full_name": form.full_name.data,
            "skills": form.skills.data,
            "experience": form.experience.data,
            "cover_letter": form.cover_letter.data
        }
        
        # Analyze Application
        analysis = analyze_application(job_data, app_data, resume_text)
        
        # Update Application Record with AI Results
        application.ai_status = analysis.get('ai_status', 'Under Review')
        application.match_score = analysis.get('match_score', 0)
        application.ai_explanation = analysis.get('ai_explanation', 'No explanation provided.')
        
        db.session.commit()
        
        # Email to Candidate (Status Update)
        candidate_subject = "Application Status Update"
        candidate_body = f"""
        Dear {form.full_name.data},

        Your application for {job.job_title} has been successfully reviewed by our AI screening system.

        Current Status: {application.ai_status}

        Thank you for your interest in joining {job.recruiter.company_name}.
        """
        send_email(form.email.data, candidate_subject, candidate_body)
        
        # NO Email to Recruiter (as requested)
        
        flash(f'Application submitted! Status: {application.ai_status}', 'success')
        return redirect(url_for('candidate_dashboard'))
        
    return render_template('application_form.html', form=form, job=job)

# Recruiter Dashboard
@app.route('/recruiter/dashboard', methods=['GET', 'POST'])
@login_required
def recruiter_dashboard():
    if current_user.role != 'recruiter':
        return redirect(url_for('index'))
    
    form = JobForm()
    if form.validate_on_submit():
        job = Job(
            recruiter_id=current_user.recruiter_profile.id,
            job_title=form.job_title.data,
            job_description=form.job_description.data,
            short_description=form.short_description.data,
            location=form.location.data,
            job_type=form.job_type.data,
            interview_datetime=form.interview_datetime.data,
            num_candidates=form.num_candidates.data
        )
        db.session.add(job)
        db.session.commit()
        flash('Job Posted!', 'success')
        return redirect(url_for('recruiter_dashboard'))
    
    my_jobs = Job.query.filter_by(recruiter_id=current_user.recruiter_profile.id).all()
    return render_template('recruiter_dashboard.html', form=form, jobs=my_jobs)

# Matches Route
@app.route('/matches/<int:job_id>')
@login_required
def matches(job_id):
    if current_user.role != 'recruiter':
        return redirect(url_for('index'))
    
    job = Job.query.get_or_404(job_id)
    # Ensure the recruiter owns this job
    if job.recruiter_id != current_user.recruiter_profile.id:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('recruiter_dashboard'))

    # Fetch real applications with AI data
    applications = Application.query.filter_by(job_id=job.id).order_by(Application.match_score.desc()).all()
    
    return render_template('matches.html', job=job, applications=applications)

# Logout route
@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)