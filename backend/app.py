"""
Main Flask Application for Job Recommendation System
"""

import os
from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
from datetime import datetime
import numpy as np
import json
from sqlalchemy import text

from config import config
from database import db, Candidate, Job, Recommendation, ModelMetrics
from models.scoring_models import EnsembleRecommendationModel
from utils.features import FeatureExtractor
from utils.metrics import ModelEvaluator, EvaluationMetrics


def ensure_schema_updates(app):
    """Apply small SQLite upgrades needed for local demo databases."""
    if not app.config['SQLALCHEMY_DATABASE_URI'].startswith('sqlite'):
        return

    columns = db.session.execute(text("PRAGMA table_info(candidates)")).fetchall()
    existing_columns = {column[1] for column in columns}
    upgrades = {
        'resume_filename': 'ALTER TABLE candidates ADD COLUMN resume_filename VARCHAR(255)',
        'resume_original_name': 'ALTER TABLE candidates ADD COLUMN resume_original_name VARCHAR(255)',
        'score_type': "ALTER TABLE candidates ADD COLUMN score_type VARCHAR(20) DEFAULT 'cgpa'",
        'percentage': 'ALTER TABLE candidates ADD COLUMN percentage FLOAT'
    }

    for column_name, ddl in upgrades.items():
        if column_name not in existing_columns:
            db.session.execute(text(ddl))
    db.session.commit()

    job_columns = db.session.execute(text("PRAGMA table_info(jobs)")).fetchall()
    existing_job_columns = {column[1] for column in job_columns}
    job_upgrades = {
        'source': "ALTER TABLE jobs ADD COLUMN source VARCHAR(80) DEFAULT 'manual'",
        'source_url': 'ALTER TABLE jobs ADD COLUMN source_url VARCHAR(700)',
        'external_id': 'ALTER TABLE jobs ADD COLUMN external_id VARCHAR(180)',
        'date_posted': 'ALTER TABLE jobs ADD COLUMN date_posted VARCHAR(80)'
    }

    for column_name, ddl in job_upgrades.items():
        if column_name not in existing_job_columns:
            db.session.execute(text(ddl))
    db.session.execute(text("UPDATE jobs SET min_cgpa = min_cgpa * 2 WHERE min_cgpa <= 4"))
    db.session.execute(text("UPDATE jobs SET max_cgpa = max_cgpa * 2 WHERE max_cgpa <= 4"))
    db.session.execute(text("UPDATE candidates SET cgpa = cgpa * 2 WHERE cgpa <= 4"))
    db.session.commit()


def create_app(config_name='development'):
    """Application factory"""
    app = Flask(__name__, 
                template_folder='../frontend/templates',
                static_folder='../frontend/static')
    
    # Load configuration
    app.config.from_object(config[config_name])
    app.config['RAPIDAPI_KEY'] = os.getenv(
    'RAPIDAPI_KEY',
    'fa98aa874msh589499f0f339e8ap19728cjsn8c26ac0d955b'
)
    # Initialize extensions
    db.init_app(app)
    CORS(app)
    
    # Create database tables
    with app.app_context():
        db.create_all()
        ensure_schema_updates(app)
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # Register blueprints
    from routes import api_bp, web_bp
    app.register_blueprint(api_bp, url_prefix='/api')
    app.register_blueprint(web_bp)
    
    return app


app = create_app(os.environ.get('FLASK_ENV', 'development'))


# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Resource not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return jsonify({'error': 'Internal server error'}), 500


@app.errorhandler(400)
def bad_request(error):
    return jsonify({'error': 'Bad request'}), 400


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
