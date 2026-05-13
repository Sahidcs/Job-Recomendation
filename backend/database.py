"""
Database Models and ORM setup
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()


class Candidate(db.Model):
    """Student/Candidate Model"""
    __tablename__ = 'candidates'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(20))
    cgpa = db.Column(db.Float, nullable=False)
    score_type = db.Column(db.String(20), default='cgpa')
    percentage = db.Column(db.Float)
    years_of_experience = db.Column(db.Integer, default=0)
    preferred_location = db.Column(db.String(120))
    bio = db.Column(db.Text)
    resume_filename = db.Column(db.String(255))
    resume_original_name = db.Column(db.String(255))
    
    # JSON fields for dynamic data
    skills = db.Column(db.JSON, default=[])  # List of skills
    domains = db.Column(db.JSON, default=[])  # List of domains/industries
    previous_roles = db.Column(db.JSON, default=[])  # Previous job titles
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship
    recommendations = db.relationship('Recommendation', backref='candidate', lazy='dynamic', cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'phone': self.phone,
            'cgpa': self.cgpa,
            'score_type': self.score_type or 'cgpa',
            'percentage': self.percentage,
            'years_of_experience': self.years_of_experience,
            'preferred_location': self.preferred_location,
            'bio': self.bio,
            'resume_filename': self.resume_filename,
            'resume_original_name': self.resume_original_name,
            'resume_url': f'/api/candidates/{self.id}/resume' if self.resume_filename else None,
            'skills': self.skills or [],
            'domains': self.domains or [],
            'previous_roles': self.previous_roles or [],
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<Candidate {self.name}>'


class Job(db.Model):
    """Job Listing Model"""
    __tablename__ = 'jobs'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    company = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    
    # Requirements
    required_skills = db.Column(db.JSON, default=[])  # List of required skills
    domains = db.Column(db.JSON, default=[])  # Industry/domain
    locations = db.Column(db.JSON, default=[])  # List of job locations
    
    # Experience requirements
    min_experience = db.Column(db.Integer, default=0)
    max_experience = db.Column(db.Integer, default=10)
    
    # Education requirements
    min_cgpa = db.Column(db.Float, default=4.0)
    max_cgpa = db.Column(db.Float, default=8.0)
    
    salary_min = db.Column(db.Float)
    salary_max = db.Column(db.Float)
    job_type = db.Column(db.String(50))  # Full-time, Part-time, Contract, etc.
    source = db.Column(db.String(80), default='manual')
    source_url = db.Column(db.String(700))
    external_id = db.Column(db.String(180))
    date_posted = db.Column(db.String(80))
    
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship
    recommendations = db.relationship('Recommendation', backref='job', lazy='dynamic', cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'company': self.company,
            'description': self.description,
            'required_skills': self.required_skills or [],
            'domains': self.domains or [],
            'locations': self.locations or [],
            'min_experience': self.min_experience,
            'max_experience': self.max_experience,
            'min_cgpa': self.min_cgpa,
            'max_cgpa': self.max_cgpa,
            'salary_min': self.salary_min,
            'salary_max': self.salary_max,
            'job_type': self.job_type,
            'source': self.source or 'manual',
            'source_url': self.source_url,
            'external_id': self.external_id,
            'date_posted': self.date_posted,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<Job {self.title} at {self.company}>'


class Recommendation(db.Model):
    """Job Recommendation Model"""
    __tablename__ = 'recommendations'
    
    id = db.Column(db.Integer, primary_key=True)
    candidate_id = db.Column(db.Integer, db.ForeignKey('candidates.id'), nullable=False)
    job_id = db.Column(db.Integer, db.ForeignKey('jobs.id'), nullable=False)
    
    # Scores from different models
    slsqp_score = db.Column(db.Float)
    logistic_score = db.Column(db.Float)
    random_forest_score = db.Column(db.Float)
    
    # Final aggregated score
    final_score = db.Column(db.Float, nullable=False)
    rank = db.Column(db.Integer)  # Rank among recommendations for this candidate
    
    # Feature vector (stored as JSON for analysis)
    features = db.Column(db.JSON)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'candidate_id': self.candidate_id,
            'job_id': self.job_id,
            'slsqp_score': self.slsqp_score,
            'logistic_score': self.logistic_score,
            'random_forest_score': self.random_forest_score,
            'final_score': self.final_score,
            'rank': self.rank,
            'features': self.features or {},
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<Recommendation {self.candidate_id} -> {self.job_id}>'


class ModelMetrics(db.Model):
    """Store evaluation metrics for models"""
    __tablename__ = 'model_metrics'
    
    id = db.Column(db.Integer, primary_key=True)
    model_name = db.Column(db.String(100), nullable=False)
    
    # Metrics
    mse = db.Column(db.Float)  # Mean Squared Error
    rmse = db.Column(db.Float)  # Root Mean Squared Error
    mae = db.Column(db.Float)  # Mean Absolute Error
    ndcg = db.Column(db.Float)  # Normalized Discounted Cumulative Gain
    
    # Additional info
    test_size = db.Column(db.Integer)
    training_time = db.Column(db.Float)  # in seconds
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'model_name': self.model_name,
            'mse': self.mse,
            'rmse': self.rmse,
            'mae': self.mae,
            'ndcg': self.ndcg,
            'test_size': self.test_size,
            'training_time': self.training_time,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<ModelMetrics {self.model_name}>'
