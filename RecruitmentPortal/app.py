import os
import logging
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from functools import wraps
from models import db, User, Job, Application, Interview

# Configure logging for debugging
logging.basicConfig(level=logging.DEBUG)

app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "dev-secret-key-change-in-production")

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///recruitment.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db.init_app(app)
from sqlalchemy import event
from sqlalchemy.engine import Engine

@event.listens_for(Engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Admin required decorator
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('Access denied. Admin privileges required.', 'error')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

# Create database tables and default admin user
with app.app_context():
    db.create_all()
    
    # Create default admin user if not exists
    admin = User.query.filter_by(email='admin@company.com').first()
    if not admin:
        admin = User(
            name='HR Admin',
            email='admin@company.com',
            phone='555-0100',
            role='admin'
        )
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()

@app.route('/')
def index():
    """Home page - redirect to appropriate dashboard if logged in"""
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('admin_dashboard'))
        elif current_user.role == 'candidate':
            return redirect(url_for('candidate_dashboard'))
    return render_template('home.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page for both admin and candidate"""
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        if not email or not password:
            flash('Please fill in all fields', 'error')
            return render_template('login.html')
        
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user)
            flash(f'Welcome back, {user.name}!', 'success')
            
            if user.role == 'admin':
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('candidate_dashboard'))
        else:
            flash('Invalid email or password', 'error')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Registration page for candidates only"""
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        # Validation
        if not all([name, email, phone, password, confirm_password]):
            flash('Please fill in all fields', 'error')
            return render_template('register.html')
        
        if password != confirm_password:
            flash('Passwords do not match', 'error')
            return render_template('register.html')
        
        if len(password) < 6:
            flash('Password must be at least 6 characters long', 'error')
            return render_template('register.html')
        
        # Check if email already exists
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'error')
            return render_template('register.html')
        
        # Create new candidate
        user = User(
            name=name,
            email=email,
            phone=phone,
            role='candidate'
        )
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    """Logout and clear session"""
    logout_user()
    flash('You have been logged out', 'info')
    return redirect(url_for('login'))

# Admin Routes
@app.route('/admin/dashboard')
@login_required
@admin_required
def admin_dashboard():
    """Admin dashboard with overview statistics"""
    stats = {
        'total_jobs': Job.query.count(),
        'total_applications': Application.query.count(),
        'total_candidates': User.query.filter_by(role='candidate').count(),
        'pending_applications': Application.query.filter_by(status='pending').count()
    }
    
    recent_applications = Application.query.order_by(Application.applied_at.desc()).limit(5).all()
    
    return render_template('admin/dashboard.html', stats=stats, recent_applications=recent_applications)

@app.route('/admin/jobs')
@login_required
@admin_required
def admin_jobs():
    """Admin job management page"""
    jobs = Job.query.all()
    return render_template('admin/jobs.html', jobs=jobs)

@app.route('/admin/jobs/new', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_job_new():
    """Create new job posting"""
    if request.method == 'POST':
        title = request.form.get('title')
        department = request.form.get('department')
        description = request.form.get('description')
        qualifications = request.form.get('qualifications')
        salary_range = request.form.get('salary_range')
        deadline = request.form.get('deadline')
        
        # Validation
        if not all([title, department, description]):
            flash('Please fill in required fields', 'error')
            return render_template('admin/job_form.html', job=None)
        
        job = Job(
            title=title,
            department=department,
            description=description,
            qualifications=qualifications,
            salary_range=salary_range,
            deadline=datetime.strptime(deadline, '%Y-%m-%d').date() if deadline else None,
            status='active'
        )
        
        db.session.add(job)
        db.session.commit()
        flash('Job posting created successfully!', 'success')
        return redirect(url_for('admin_jobs'))
    
    return render_template('admin/job_form.html', job=None)

@app.route('/admin/jobs/<int:job_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_job_edit(job_id):
    """Edit existing job posting"""
    job = Job.query.get_or_404(job_id)
    
    if request.method == 'POST':
        job.title = request.form.get('title')
        job.department = request.form.get('department')
        job.description = request.form.get('description')
        job.qualifications = request.form.get('qualifications')
        job.salary_range = request.form.get('salary_range')
        job.status = request.form.get('status', 'active')
        
        deadline = request.form.get('deadline')
        job.deadline = datetime.strptime(deadline, '%Y-%m-%d').date() if deadline else None
        
        if not all([job.title, job.department, job.description]):
            flash('Please fill in required fields', 'error')
            return render_template('admin/job_form.html', job=job)
        
        db.session.commit()
        flash('Job posting updated successfully!', 'success')
        return redirect(url_for('admin_jobs'))
    
    return render_template('admin/job_form.html', job=job)

@app.route('/admin/jobs/<int:job_id>/delete', methods=['POST'])
@login_required
@admin_required
def admin_job_delete(job_id):
    """Delete job posting"""
    job = Job.query.get_or_404(job_id)
    db.session.delete(job)
    db.session.commit()
    flash('Job posting deleted successfully!', 'success')
    return redirect(url_for('admin_jobs'))

@app.route('/admin/applications')
@login_required
@admin_required
def admin_applications():
    """View all applications"""
    applications = Application.query.order_by(Application.applied_at.desc()).all()
    return render_template('admin/applications.html', applications=applications)

@app.route('/admin/applications/<int:app_id>/update_status', methods=['POST'])
@login_required
@admin_required
def admin_update_application_status(app_id):
    """Update application status"""
    application = Application.query.get_or_404(app_id)
    new_status = request.form.get('status')
    application.status = new_status
    db.session.commit()
    flash('Application status updated successfully!', 'success')
    return redirect(url_for('admin_applications'))

@app.route('/admin/interviews')
@login_required
@admin_required
def admin_interviews():
    """Manage interviews"""
    interviews = Interview.query.all()
    applications = Application.query.filter_by(status='shortlisted').all()
    return render_template('admin/interviews.html', interviews=interviews, applications=applications)

@app.route('/admin/interviews/schedule', methods=['POST'])
@login_required
@admin_required
def admin_schedule_interview():
    """Schedule an interview"""
    application_id = int(request.form.get('application_id'))
    interview_date = request.form.get('interview_date')
    interview_time = request.form.get('interview_time')
    interviewer = request.form.get('interviewer')
    location = request.form.get('location')
    
    if not all([application_id, interview_date, interview_time, interviewer]):
        flash('Please fill in all required fields', 'error')
        return redirect(url_for('admin_interviews'))
    
    interview = Interview(
        application_id=application_id,
        interview_date=datetime.strptime(interview_date, '%Y-%m-%d').date(),
        interview_time=datetime.strptime(interview_time, '%H:%M').time(),
        interviewer=interviewer,
        location=location,
        status='scheduled'
    )
    
    db.session.add(interview)
    # Update application status to interviewed
    application = Application.query.get(application_id)
    application.status = 'interviewed'
    db.session.commit()
    flash('Interview scheduled successfully!', 'success')
    return redirect(url_for('admin_interviews'))

# Candidate Routes
@app.route('/candidate/dashboard')
@login_required
def candidate_dashboard():
    """Candidate dashboard"""
    if current_user.role != 'candidate':
        return redirect(url_for('admin_dashboard'))
    
    # Get candidate's applications
    user_applications = Application.query.filter_by(candidate_id=current_user.id).all()
    
    # Get recent active jobs
    active_jobs = Job.query.filter_by(status='active').limit(5).all()
    
    stats = {
        'total_applications': len(user_applications),
        'pending_applications': len([app for app in user_applications if app.status == 'pending']),
        'active_jobs': Job.query.filter_by(status='active').count()
    }
    
    return render_template('candidate/dashboard.html', user=current_user, stats=stats, recent_jobs=active_jobs)

@app.route('/candidate/jobs')
@login_required
def candidate_jobs():
    """Browse available jobs"""
    if current_user.role != 'candidate':
        return redirect(url_for('admin_dashboard'))
    
    active_jobs = Job.query.filter_by(status='active').all()
    applied_jobs = [app.job_id for app in Application.query.filter_by(candidate_id=current_user.id).all()]
    
    return render_template('candidate/jobs.html', jobs=active_jobs, applied_jobs=applied_jobs)

@app.route('/candidate/jobs/<int:job_id>/apply', methods=['GET', 'POST'])
@login_required
def candidate_apply(job_id):
    """Apply for a job"""
    if current_user.role != 'candidate':
        return redirect(url_for('admin_dashboard'))
    
    job = Job.query.get_or_404(job_id)
    if job.status != 'active':
        flash('Job not found or no longer available', 'error')
        return redirect(url_for('candidate_jobs'))
    
    # Check if already applied
    existing_application = Application.query.filter_by(
        candidate_id=current_user.id, 
        job_id=job_id
    ).first()
    
    if existing_application:
        flash('You have already applied for this job', 'warning')
        return redirect(url_for('candidate_jobs'))
    
    if request.method == 'POST':
        cover_letter = request.form.get('cover_letter')
        
        application = Application(
            candidate_id=current_user.id,
            job_id=job_id,
            cover_letter=cover_letter,
            status='pending'
        )
        
        db.session.add(application)
        db.session.commit()
        flash('Application submitted successfully!', 'success')
        return redirect(url_for('candidate_applications'))
    
    return render_template('candidate/apply.html', job=job, user=current_user)

@app.route('/candidate/applications')
@login_required
def candidate_applications():
    """View application history"""
    if current_user.role != 'candidate':
        return redirect(url_for('admin_dashboard'))
    
    user_applications = Application.query.filter_by(candidate_id=current_user.id).order_by(Application.applied_at.desc()).all()
    return render_template('candidate/applications.html', applications=user_applications)

@app.route('/candidate/profile', methods=['GET', 'POST'])
@login_required
def candidate_profile():
    """Edit candidate profile"""
    if current_user.role != 'candidate':
        return redirect(url_for('admin_dashboard'))
    
    if request.method == 'POST':
        current_user.name = request.form.get('name')
        current_user.phone = request.form.get('phone')
        current_user.skills = request.form.get('skills')
        current_user.experience = request.form.get('experience')
        current_user.education = request.form.get('education')
        
        if not current_user.name:
            flash('Name is required', 'error')
            return render_template('candidate/profile.html', user=current_user)
        
        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('candidate_profile'))
    
    return render_template('candidate/profile.html', user=current_user)

# Template helper functions
@app.template_global()
def get_job_title(job_id):
    job = Job.query.get(job_id)
    return job.title if job else 'Unknown Job'

@app.template_global()
def get_candidate_name(candidate_id):
    user = User.query.get(candidate_id)
    return user.name if user else 'Unknown Candidate'

@app.template_global()
def get_application_by_id(app_id):
    return Application.query.get(app_id)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)