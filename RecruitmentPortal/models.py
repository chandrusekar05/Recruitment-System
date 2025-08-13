from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(20))
    password_hash = db.Column(db.String(128))
    role = db.Column(db.String(20), nullable=False)  # 'admin' or 'candidate'

    # Candidate-related profile
    skills = db.Column(db.String(255))
    experience = db.Column(db.String(255))
    education = db.Column(db.String(255))

    applications = db.relationship('Application', backref='candidate', cascade='all, delete', passive_deletes=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Job(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    department = db.Column(db.String(100))
    description = db.Column(db.Text)
    qualifications = db.Column(db.Text)
    salary_range = db.Column(db.String(50))
    deadline = db.Column(db.Date)
    status = db.Column(db.String(20), default='active')

    applications = db.relationship('Application', backref='job', cascade='all, delete', passive_deletes=True)


class Application(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    candidate_id = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='CASCADE'), nullable=False)
    job_id = db.Column(db.Integer, db.ForeignKey('job.id', ondelete='CASCADE'), nullable=False)
    cover_letter = db.Column(db.Text)
    status = db.Column(db.String(20), default='pending')
    applied_at = db.Column(db.DateTime, default=db.func.now())

    interview = db.relationship('Interview', backref='application', cascade='all, delete', passive_deletes=True, uselist=False)


class Interview(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    application_id = db.Column(db.Integer, db.ForeignKey('application.id', ondelete='CASCADE'), nullable=False)
    interview_date = db.Column(db.Date)
    interview_time = db.Column(db.Time)
    interviewer = db.Column(db.String(100))
    location = db.Column(db.String(100))
    status = db.Column(db.String(20), default='scheduled')
