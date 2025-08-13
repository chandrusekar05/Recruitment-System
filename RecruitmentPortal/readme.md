# Recruitment System

## Overview

A Flask-based web application for managing recruitment processes, featuring role-based access control for administrators and candidates. The system allows HR administrators to post jobs, manage applications, and schedule interviews, while candidates can browse jobs, submit applications, and track their progress.

## System Architecture

### Backend Architecture
- **Framework**: Flask (Python web framework)
- **Database**: SQLite with SQLAlchemy ORM
- **Authentication**: Flask-Login with session-based authentication and password hashing
- **Role Management**: Two-tier role system (admin/candidate)

### Frontend Architecture
- **Template Engine**: Jinja2 (Flask's default)
- **UI Framework**: Bootstrap 5 with dark theme
- **Icons**: Feather Icons
- **Responsive Design**: Mobile-first approach

### Security
- **Password Security**: Werkzeug password hashing
- **Session Management**: Flask sessions with configurable secret key
- **Access Control**: Decorator-based route protection (@login_required, @admin_required)

## Key Components

### Authentication System (`auth.py`)
- Login/logout functionality
- Role-based access decorators
- Session management

### Data Layer (`models.py`)
- SQLAlchemy ORM models for all entities
- Database relationships and foreign keys
- Automatic timestamping for audit trail
- Built-in password hashing methods

### Web Application (`app.py`)
- Route handling for both admin and candidate flows
- Form processing and validation
- Flash messaging system
- Role-based redirections

### Template Structure
- **Base Template**: Common layout with navigation
- **Admin Templates**: Dashboard, jobs, applications, interviews
- **Candidate Templates**: Dashboard, job browsing, applications
- **Authentication Templates**: Login and registration

## Data Flow

### User Registration & Authentication
1. New candidates register via `/register`
2. Credentials stored with hashed passwords
3. Login validates credentials and establishes session
4. Role-based redirection to appropriate dashboard

### Job Management (Admin)
1. Admin creates job postings with details
2. Jobs stored in memory with unique IDs
3. Jobs displayed to candidates for applications

### Application Process
1. Candidates browse active job listings
2. Submit applications with cover letters
3. Applications tracked with status updates
4. Admin reviews and updates application status

### Interview Scheduling
1. Admin schedules interviews for qualified candidates
2. Interview details stored and tracked
3. Status updates throughout interview process

## External Dependencies

### Python Packages
- **Flask**: Web framework
- **Werkzeug**: Password hashing and utilities
- **datetime**: Date/time handling
- **threading**: Thread-safe operations
- **logging**: Application logging
- **functools**: Decorator utilities

### Frontend Dependencies (CDN)
- **Bootstrap 5**: UI framework with dark theme
- **Feather Icons**: Icon library
- **Font loading**: Bootstrap agent theme

## Deployment Strategy

### Development Setup
- Application runs on `0.0.0.0:5000` in debug mode
- Environment variables for configuration
- Session secret configurable via `SESSION_SECRET` env var

### Production Considerations
- Session secret must be changed from default
- Debug mode should be disabled
- Consider persistent storage solution
- Implement proper logging configuration

### Data Persistence
- Current implementation uses in-memory storage
- Data is lost on application restart
- Suitable for development and testing
- Production deployment would require database integration

## Changelog
- June 29, 2025. Initial setup with in-memory data store
- June 29, 2025. Converted to SQLite database with SQLAlchemy ORM and Flask-Login authentication

## User Preferences

Preferred communication style: Simple, everyday language.