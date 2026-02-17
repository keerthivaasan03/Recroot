from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, TextAreaField, IntegerField, SelectField, DateField, SubmitField, PasswordField
from wtforms.validators import DataRequired, Email, Length, URL, EqualTo

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    login_as = SelectField('Login As', choices=[('candidate', 'Candidate'), ('recruiter', 'Recruiter')], validators=[DataRequired()])
    submit = SubmitField('Login')

class OTPForm(FlaskForm):
    otp = StringField('Enter OTP', validators=[DataRequired(), Length(min=6, max=6)])
    submit = SubmitField('Verify')

class CandidateSignupForm(FlaskForm):
    name = StringField('Full Name', validators=[DataRequired()])
    email = StringField('Email ID', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    phone = StringField('Phone Number', validators=[DataRequired()])
    dob = DateField('Date of Birth', format='%Y-%m-%d', validators=[DataRequired()])
    gender = SelectField('Gender', choices=[('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')], validators=[DataRequired()])
    submit = SubmitField('Register')

class RecruiterSignupForm(FlaskForm):
    name = StringField('Recruiter Name', validators=[DataRequired()])
    company = StringField('Company Name', validators=[DataRequired()])
    email = StringField('Official Email ID', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    linkedin = StringField('LinkedIn Profile URL', validators=[DataRequired(), URL()])
    submit = SubmitField('Register')

class JobForm(FlaskForm):
    job_title = StringField('Job Role', validators=[DataRequired()])
    job_description = TextAreaField('Job Description', validators=[DataRequired()])
    interview_datetime = StringField('Scheduled Interview', validators=[DataRequired()])
    job_type = SelectField('Job Type', choices=[('Full-time', 'Full-time'), ('Part-time', 'Part-time'), ('Contract', 'Contract'), ('Internship', 'Internship')], validators=[DataRequired()])
    location = StringField('Location', validators=[DataRequired()])
    short_description = StringField('Short Description', validators=[DataRequired(), Length(max=200)])
    num_candidates = IntegerField('Number of candidates needed', validators=[DataRequired()], default=1)
    num_candidates = IntegerField('Number of candidates needed', validators=[DataRequired()], default=1)
    submit = SubmitField('Post Job')

class ApplicationForm(FlaskForm):
    full_name = StringField('Full Name', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    phone = StringField('Phone Number', validators=[DataRequired()])
    resume = FileField('Resume (PDF)', validators=[DataRequired(), FileAllowed(['pdf'], 'Only PDFs allowed!')])
    experience = TextAreaField('Experience', validators=[DataRequired()])
    skills = TextAreaField('Skills', validators=[DataRequired()])
    cover_letter = TextAreaField('Cover Letter', validators=[DataRequired()])
    submit = SubmitField('Submit Application')