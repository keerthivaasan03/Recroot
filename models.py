from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
import hashlib, os, random

db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(100), unique=True, nullable=False)
    role = db.Column(db.String(20), nullable=False) # 'candidate' or 'recruiter'
    password_hash = db.Column(db.String(128))
    is_verified = db.Column(db.Boolean, default=False)
    otp_secret = db.Column(db.String(6))
    otp_expiry = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship to specific profiles
    candidate_profile = db.relationship('Candidate', backref='user', uselist=False)
    recruiter_profile = db.relationship('Recruiter', backref='user', uselist=False)

    def set_password(self, password):
        from werkzeug.security import generate_password_hash
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        from werkzeug.security import check_password_hash
        return check_password_hash(self.password_hash, password)

    def generate_otp(self):
        self.otp_secret = str(random.randint(100000, 999999))
        self.otp_expiry = datetime.utcnow() # In a real app, set expiry time
        return self.otp_secret

    def verify_otp(self, otp):
        if self.otp_secret == otp:
            self.is_verified = True
            self.otp_secret = None # Clear OTP after use
            return True
        return False

class Candidate(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    dob = db.Column(db.Date)
    gender = db.Column(db.String(20))
    phone = db.Column(db.String(20))
    resume_path = db.Column(db.String(200))
    about = db.Column(db.Text)

class Recruiter(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    company_name = db.Column(db.String(100), nullable=False)
    linkedin_url = db.Column(db.String(200))
    
    jobs = db.relationship('Job', backref='recruiter', lazy=True)

class Job(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    recruiter_id = db.Column(db.Integer, db.ForeignKey('recruiter.id'), nullable=False)
    job_title = db.Column(db.String(100), nullable=False)
    job_description = db.Column(db.Text, nullable=False)
    interview_datetime = db.Column(db.String(50))
    num_candidates = db.Column(db.Integer, default=1)
    location = db.Column(db.String(100))
    job_type = db.Column(db.String(50)) # e.g., Full-time, Part-time, Internship
    short_description = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Application(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey('job.id'), nullable=False)
    candidate_id = db.Column(db.Integer, db.ForeignKey('candidate.id'), nullable=False)
    status = db.Column(db.String(20), default='Pending') # Pending, Selected, Rejected
    
    # Application details
    full_name = db.Column(db.String(100))
    email = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    resume_path = db.Column(db.String(200))
    experience = db.Column(db.Text)
    skills = db.Column(db.Text)
    cover_letter = db.Column(db.Text)
    
    # AI Analysis
    ai_status = db.Column(db.String(50)) # 'Shortlisted', 'Not Shortlisted', 'Under Review'
    ai_explanation = db.Column(db.Text)
    match_score = db.Column(db.Integer)
    
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)

    job = db.relationship('Job', backref='applications')
    candidate = db.relationship('Candidate', backref='applications')