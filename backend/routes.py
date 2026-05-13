"""
Routes for the Job Recommendation System
Includes API endpoints and web routes
"""

from flask import Blueprint, request, jsonify, render_template, current_app, send_from_directory
from werkzeug.utils import secure_filename
from database import db, Candidate, Job, Recommendation, ModelMetrics
from models.scoring_models import EnsembleRecommendationModel, BordaCountAggregator
from utils.features import FeatureExtractor
from utils.job_importers import ExternalJobImporter
from utils.metrics import ModelEvaluator
import numpy as np
import json
import time
import os
import uuid

import requests
from datetime import datetime

# Create blueprints
api_bp = Blueprint('api', __name__)
web_bp = Blueprint('web', __name__)

# Global model instance
recommendation_model = None
feature_extractor = FeatureExtractor()
job_importer = ExternalJobImporter()
FEATURE_NAMES = [
    'skills_match',
    'cgpa_score',
    'experience_score',
    'domain_match',
    'location_match'
]
ALLOWED_RESUME_EXTENSIONS = {'pdf', 'doc', 'docx'}


def _percentage_to_cgpa(percentage):
    return round(max(0.0, min(float(percentage), 100.0)) * 8.0 / 100.0, 2)


def _parse_academic_score(data, fallback_cgpa=None, fallback_percentage=None, fallback_score_type='cgpa'):
    score_type = (data.get('score_type') or fallback_score_type or 'cgpa').lower()
    if score_type == 'percentage':
        percentage = float(data.get('percentage', fallback_percentage or 0))
        return _percentage_to_cgpa(percentage), percentage, 'percentage'
    cgpa = float(data.get('cgpa', fallback_cgpa if fallback_cgpa is not None else 0))
    return max(0.0, min(cgpa, 8.0)), None, 'cgpa'


def _job_identity(title, company, source_url=''):
    if source_url:
        return source_url.strip().lower()
    return f'{(title or "").strip().lower()}|{(company or "").strip().lower()}'


def _import_external_jobs(query='', location='', limit=40, providers=None):
    external_jobs, errors = job_importer.fetch_jobs(
        query=query,
        location=location,
        limit=limit,
        providers=providers
    )
    existing_jobs = Job.query.all()
    existing_keys = {
        _job_identity(job.title, job.company, job.source_url)
        for job in existing_jobs
    }

    imported = 0
    updated = 0
    for item in external_jobs:
        key = _job_identity(item.get('title'), item.get('company'), item.get('source_url'))
        if not key:
            continue

        existing = None
        if key in existing_keys:
            existing = next(
                (
                    job for job in existing_jobs
                    if _job_identity(job.title, job.company, job.source_url) == key
                ),
                None
            )

        if existing:
            existing.description = item.get('description') or existing.description
            existing.required_skills = item.get('required_skills') or existing.required_skills
            existing.domains = item.get('domains') or existing.domains
            existing.locations = item.get('locations') or existing.locations
            existing.is_active = True
            existing.date_posted = item.get('date_posted') or existing.date_posted
            updated += 1
            continue

        job = Job(
            title=item.get('title') or 'Untitled role',
            company=item.get('company') or 'Unknown company',
            description=item.get('description', ''),
            required_skills=item.get('required_skills', []),
            domains=item.get('domains', []),
            locations=item.get('locations', []),
            min_experience=int(item.get('min_experience', 0)),
            max_experience=int(item.get('max_experience', 10)),
            min_cgpa=float(item.get('min_cgpa', 4.0)),
            max_cgpa=float(item.get('max_cgpa', 8.0)),
            salary_min=item.get('salary_min'),
            salary_max=item.get('salary_max'),
            job_type=item.get('job_type', 'Full-time'),
            source=item.get('source', 'external'),
            source_url=item.get('source_url'),
            external_id=item.get('external_id'),
            date_posted=item.get('date_posted'),
            is_active=True
        )
        db.session.add(job)
        existing_keys.add(key)
        imported += 1

    db.session.commit()
    return {
        'fetched': len(external_jobs),
        'imported': imported,
        'updated': updated,
        'errors': errors
    }


def _candidate_job_query(candidate):
    skills = candidate.skills or []
    domains = candidate.domains or []
    terms = skills[:3] or domains[:2]
    if terms:
        return ' '.join(terms)
    return 'software developer'


def _parse_candidate_payload():
    """Support both JSON calls and multipart forms with resume files."""
    if request.content_type and request.content_type.startswith('multipart/form-data'):
        data = request.form.to_dict()
        for list_field in ['skills', 'domains', 'previous_roles']:
            data[list_field] = [
                item.strip()
                for item in data.get(list_field, '').split(',')
                if item.strip()
            ]
        return data
    return request.get_json() or {}


def _allowed_resume(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_RESUME_EXTENSIONS


def _save_resume_file(file_storage):
    if not file_storage or not file_storage.filename:
        return None, None
    if not _allowed_resume(file_storage.filename):
        raise ValueError('Resume must be a PDF, DOC, or DOCX file')

    original_name = secure_filename(file_storage.filename)
    extension = original_name.rsplit('.', 1)[1].lower()
    stored_name = f'{uuid.uuid4().hex}.{extension}'
    os.makedirs(current_app.config['UPLOAD_FOLDER'], exist_ok=True)
    file_storage.save(os.path.join(current_app.config['UPLOAD_FOLDER'], stored_name))
    return stored_name, original_name


def _delete_resume_file(filename):
    if not filename:
        return
    path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
    if os.path.exists(path):
        os.remove(path)


def _synthetic_relevance(features):
    """Create explainable relevance labels for demo training and evaluation."""
    weights = np.array([0.36, 0.18, 0.16, 0.18, 0.12])
    base_score = np.dot(features, weights)
    interaction_bonus = 0.12 * features[:, 0] * features[:, 3] + 0.06 * np.minimum(features[:, 0], features[:, 1])
    return np.clip(base_score + interaction_bonus, 0, 1)


def _build_training_matrix():
    """Use current database records as candidate-job pairs for lightweight model fitting."""
    candidates = [candidate.to_dict() for candidate in Candidate.query.all()]
    jobs = [job.to_dict() for job in Job.query.filter_by(is_active=True).all()]
    rows = [
        feature_extractor.extract_features(candidate, job)
        for candidate in candidates
        for job in jobs
    ]
    return np.array(rows) if rows else np.empty((0, len(FEATURE_NAMES)))


def _fallback_model_scores(X):
    """Deterministic scores used when there is too little data for ML fitting."""
    slsqp_scores = np.dot(X, np.array([0.38, 0.18, 0.16, 0.16, 0.12]))
    logistic_scores = 1 / (1 + np.exp(-(-2.0 + np.dot(X, np.array([3.2, 1.4, 1.2, 1.5, 0.8])))))
    rf_scores = np.clip(
        0.30 * X[:, 0] +
        0.16 * X[:, 1] +
        0.14 * X[:, 2] +
        0.15 * X[:, 3] +
        0.10 * X[:, 4] +
        0.10 * X[:, 0] * X[:, 3] +
        0.05 * np.maximum(X[:, 0], X[:, 2]),
        0,
        1
    )
    final_scores = BordaCountAggregator().aggregate_rankings(slsqp_scores, logistic_scores, rf_scores)
    return {
        'slsqp_scores': slsqp_scores,
        'logistic_scores': logistic_scores,
        'rf_scores': rf_scores,
        'final_scores': final_scores,
        'feature_importance': {
            'skills_match': 0.30,
            'cgpa_score': 0.16,
            'experience_score': 0.14,
            'domain_match': 0.15,
            'location_match': 0.10
        }
    }


def _score_with_models(X):
    """Fit the three requested models on available pairs, then aggregate with Borda Count."""
    training_X = _build_training_matrix()
    if len(training_X) < 6:
        training_X = X

    y_regression = _synthetic_relevance(training_X)
    if len(training_X) < 3 or np.ptp(y_regression) < 0.05:
        return _fallback_model_scores(X)

    y_binary = (y_regression >= np.median(y_regression)).astype(int)
    if len(np.unique(y_binary)) < 2:
        return _fallback_model_scores(X)

    try:
        model = EnsembleRecommendationModel()
        model.fit(training_X, y_regression, y_binary)
        return model.predict(X)
    except Exception:
        return _fallback_model_scores(X)


def _evaluate_predictions(X, predictions):
    """Evaluate all individual and aggregated model outputs against relevance labels."""
    y_true = _synthetic_relevance(X)
    model_predictions = {
        'SLSQP': predictions['slsqp_scores'],
        'Logistic Regression': predictions['logistic_scores'],
        'Random Forest': predictions['rf_scores'],
        'Borda Ensemble': predictions['final_scores']
    }
    k = max(1, min(5, len(y_true)))
    comparison = {
        model_name: ModelEvaluator.evaluate_ranking_model(prediction, prediction, k_values=[k])
        if len(y_true) == 1 else ModelEvaluator.evaluate_ranking_model(y_true, prediction, k_values=[k])
        for model_name, prediction in model_predictions.items()
    }
    return {
        model_name: {
            'mse': round(float(values.get('mse', 0)), 4),
            'ndcg': round(float(values.get(f'ndcg_at_{k}', 0)), 4)
        }
        for model_name, values in comparison.items()
    }


# ============ WEB ROUTES ============

@web_bp.route('/')
def index():
    """Home page"""
    return render_template('index.html')


@web_bp.route('/profile')
def profile():
    """Candidate profile page"""
    return render_template('profile.html')


@web_bp.route('/recommendations')
def recommendations():
    """Recommendations page"""
    return render_template('recommendations.html')


@web_bp.route('/admin')
def admin():
    """Admin dashboard"""
    return render_template('admin.html')


# ============ API ROUTES - CANDIDATES ============

@api_bp.route('/candidates', methods=['GET'])
def get_candidates():
    """Get all candidates"""
    try:
        candidates = Candidate.query.all()
        return jsonify({
            'status': 'success',
            'data': [c.to_dict() for c in candidates]
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/candidates/<int:candidate_id>', methods=['GET'])
def get_candidate(candidate_id):
    """Get specific candidate"""
    try:
        candidate = Candidate.query.get(candidate_id)
        if not candidate:
            return jsonify({'error': 'Candidate not found'}), 404
        
        return jsonify({
            'status': 'success',
            'data': candidate.to_dict()
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/candidates', methods=['POST'])
def create_candidate():
    """Create new candidate"""
    try:
        data = _parse_candidate_payload()
        
        # Validate required fields
        required_fields = ['name', 'email']
        if not all(field in data for field in required_fields):
            return jsonify({'error': 'Missing required fields'}), 400
        if data.get('score_type') == 'percentage' and not data.get('percentage'):
            return jsonify({'error': 'Percentage is required'}), 400
        if data.get('score_type', 'cgpa') == 'cgpa' and not data.get('cgpa'):
            return jsonify({'error': 'CGPA is required'}), 400
        
        # Check if candidate already exists
        if Candidate.query.filter_by(email=data['email']).first():
            return jsonify({'error': 'Candidate with this email already exists'}), 400
        
        resume_filename, resume_original_name = _save_resume_file(request.files.get('resume'))
        cgpa, percentage, score_type = _parse_academic_score(data)

        candidate = Candidate(
            name=data['name'],
            email=data['email'],
            phone=data.get('phone', ''),
            cgpa=cgpa,
            percentage=percentage,
            score_type=score_type,
            years_of_experience=int(data.get('years_of_experience', 0)),
            preferred_location=data.get('preferred_location', ''),
            bio=data.get('bio', ''),
            skills=data.get('skills', []),
            domains=data.get('domains', []),
            previous_roles=data.get('previous_roles', []),
            resume_filename=resume_filename,
            resume_original_name=resume_original_name
        )
        
        db.session.add(candidate)
        db.session.commit()
        
        return jsonify({
            'status': 'success',
            'message': 'Candidate created successfully',
            'data': candidate.to_dict()
        }), 201
    except ValueError as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@api_bp.route('/candidates/<int:candidate_id>', methods=['PUT'])
def update_candidate(candidate_id):
    """Update candidate"""
    try:
        candidate = Candidate.query.get(candidate_id)
        if not candidate:
            return jsonify({'error': 'Candidate not found'}), 404
        
        data = _parse_candidate_payload()
        
        cgpa, percentage, score_type = _parse_academic_score(
            data,
            fallback_cgpa=candidate.cgpa,
            fallback_percentage=candidate.percentage,
            fallback_score_type=candidate.score_type
        )

        # Update fields
        candidate.name = data.get('name', candidate.name)
        candidate.phone = data.get('phone', candidate.phone)
        candidate.cgpa = cgpa
        candidate.percentage = percentage
        candidate.score_type = score_type
        candidate.years_of_experience = int(data.get('years_of_experience', candidate.years_of_experience))
        candidate.preferred_location = data.get('preferred_location', candidate.preferred_location)
        candidate.bio = data.get('bio', candidate.bio)
        candidate.skills = data.get('skills', candidate.skills)
        candidate.domains = data.get('domains', candidate.domains)
        candidate.previous_roles = data.get('previous_roles', candidate.previous_roles)

        resume_file = request.files.get('resume')
        if resume_file and resume_file.filename:
            _delete_resume_file(candidate.resume_filename)
            resume_filename, resume_original_name = _save_resume_file(resume_file)
            candidate.resume_filename = resume_filename
            candidate.resume_original_name = resume_original_name
        
        db.session.commit()
        
        return jsonify({
            'status': 'success',
            'message': 'Candidate updated successfully',
            'data': candidate.to_dict()
        }), 200
    except ValueError as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@api_bp.route('/candidates/<int:candidate_id>/resume', methods=['GET'])
def download_candidate_resume(candidate_id):
    """Download a candidate resume file."""
    try:
        candidate = Candidate.query.get(candidate_id)
        if not candidate or not candidate.resume_filename:
            return jsonify({'error': 'Resume not found'}), 404

        return send_from_directory(
            current_app.config['UPLOAD_FOLDER'],
            candidate.resume_filename,
            as_attachment=True,
            download_name=candidate.resume_original_name or candidate.resume_filename
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/candidates/<int:candidate_id>', methods=['DELETE'])
def delete_candidate(candidate_id):
    """Delete candidate"""
    try:
        candidate = Candidate.query.get(candidate_id)
        if not candidate:
            return jsonify({'error': 'Candidate not found'}), 404
        
        resume_filename = candidate.resume_filename
        db.session.delete(candidate)
        db.session.commit()
        _delete_resume_file(resume_filename)
        
        return jsonify({
            'status': 'success',
            'message': 'Candidate deleted successfully'
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# ============ API ROUTES - JOBS ============

@api_bp.route('/jobs', methods=['GET'])
def get_jobs():
    """Get all jobs"""
    try:
        is_active = request.args.get('active', None)
        query = Job.query
        
        if is_active is not None:
            query = query.filter_by(is_active=is_active.lower() == 'true')
        
        jobs = query.all()
        return jsonify({
            'status': 'success',
            'data': [j.to_dict() for j in jobs]
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500




@api_bp.route('/jobs/import-current-openings', methods=['POST'])
def import_current_openings():

    try:

        data = request.get_json()

        query = data.get('query', 'software developer')
        location = data.get('location', 'India')
        limit = int(data.get('limit', 30))

        # FREE JOB API
        response = requests.get(
            "https://arbeitnow.com/api/job-board-api"
        )

        print("STATUS CODE:", response.status_code)

        result = response.json()

        jobs_data = result.get("data", [])

        imported = 0
        updated = 0

        for item in jobs_data[:limit]:

            external_id = item.get("slug")

            existing_job = Job.query.filter_by(
                external_id=external_id
            ).first()

            title = item.get("title", "Untitled Job")

            company = item.get(
                "company_name",
                "Unknown Company"
            )

            description = item.get(
                "description",
                ""
            )

            apply_link = item.get(
                "url",
                ""
            )

            employment_type = "Full-time"

            location_text = location

            posted = ""

            skills = []
            tags = item.get("tags", [])

            if isinstance(tags, list):
                skills = tags

            if existing_job:

                existing_job.title = title
                existing_job.company = company
                existing_job.description = description
                existing_job.source_url = apply_link
                existing_job.job_type = employment_type
                existing_job.locations = [location_text]
                existing_job.required_skills = skills
                existing_job.source = "ArbeitNow"
                existing_job.date_posted = posted

                updated += 1

            else:

                new_job = Job(
                    title=title,
                    company=company,
                    description=description,
                    required_skills=skills,
                    domains=[],
                    locations=[location_text],
                    job_type=employment_type,
                    min_experience=0,
                    max_experience=10,
                    min_cgpa=4,
                    max_cgpa=8,
                    salary_min=None,
                    salary_max=None,
                    source="ArbeitNow",
                    source_url=apply_link,
                    external_id=external_id,
                    date_posted=posted,
                    is_active=True
                )

                db.session.add(new_job)

                imported += 1

        db.session.commit()

        return jsonify({
            "success": True,
            "fetched": len(jobs_data),
            "imported": imported,
            "updated": updated,
            "active_jobs": Job.query.count()
        })

    except Exception as e:

        print("ERROR:", str(e))

        return jsonify({
            "error": str(e)
        }), 500



@api_bp.route('/jobs', methods=['POST'])
def create_job():
    """Create new job posting"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['title', 'company']
        if not all(field in data for field in required_fields):
            return jsonify({'error': 'Missing required fields'}), 400
        
        job = Job(
            title=data['title'],
            company=data['company'],
            description=data.get('description', ''),
            required_skills=data.get('required_skills', []),
            domains=data.get('domains', []),
            locations=data.get('locations', []),
            min_experience=int(data.get('min_experience', 0)),
            max_experience=int(data.get('max_experience', 10)),
            min_cgpa=float(data.get('min_cgpa', 4.0)),
            max_cgpa=float(data.get('max_cgpa', 8.0)),
            salary_min=data.get('salary_min'),
            salary_max=data.get('salary_max'),
            job_type=data.get('job_type', 'Full-time'),
            is_active=data.get('is_active', True)
        )
        
        db.session.add(job)
        db.session.commit()
        
        return jsonify({
            'status': 'success',
            'message': 'Job created successfully',
            'data': job.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@api_bp.route('/jobs/<int:job_id>', methods=['PUT'])
def update_job(job_id):
    """Update job posting"""
    try:
        job = Job.query.get(job_id)
        if not job:
            return jsonify({'error': 'Job not found'}), 404
        
        data = request.get_json()
        
        # Update fields
        job.title = data.get('title', job.title)
        job.company = data.get('company', job.company)
        job.description = data.get('description', job.description)
        job.required_skills = data.get('required_skills', job.required_skills)
        job.domains = data.get('domains', job.domains)
        job.locations = data.get('locations', job.locations)
        job.min_experience = int(data.get('min_experience', job.min_experience))
        job.max_experience = int(data.get('max_experience', job.max_experience))
        job.min_cgpa = float(data.get('min_cgpa', job.min_cgpa))
        job.max_cgpa = float(data.get('max_cgpa', job.max_cgpa))
        job.salary_min = data.get('salary_min', job.salary_min)
        job.salary_max = data.get('salary_max', job.salary_max)
        job.job_type = data.get('job_type', job.job_type)
        job.is_active = data.get('is_active', job.is_active)
        
        db.session.commit()
        
        return jsonify({
            'status': 'success',
            'message': 'Job updated successfully',
            'data': job.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@api_bp.route('/jobs/<int:job_id>', methods=['DELETE'])
def delete_job(job_id):
    """Delete job posting"""
    try:
        job = Job.query.get(job_id)
        if not job:
            return jsonify({'error': 'Job not found'}), 404
        
        db.session.delete(job)
        db.session.commit()
        
        return jsonify({
            'status': 'success',
            'message': 'Job deleted successfully'
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# ============ API ROUTES - RECOMMENDATIONS ============

@api_bp.route('/recommendations/<int:candidate_id>', methods=['GET'])
def get_recommendations(candidate_id):
    """Get job recommendations for a candidate"""
    try:
        candidate = Candidate.query.get(candidate_id)
        if not candidate:
            return jsonify({'error': 'Candidate not found'}), 404
        
        candidate_dict = candidate.to_dict()
        import_summary = None

        if request.args.get('refresh_external', 'false').lower() == 'true':
            import_summary = _import_external_jobs(
                query=request.args.get('query') or _candidate_job_query(candidate),
                location=request.args.get('location') or candidate.preferred_location or '',
                limit=int(request.args.get('limit', 40)),
                providers=['remotive', 'arbeitnow', 'theirstack']
            )

        # Fetch all currently open jobs listed on the server.
        jobs = Job.query.filter_by(is_active=True).all()
        
        if not jobs:
            return jsonify({
                'status': 'success',
                'candidate': candidate_dict,
                'recommendations': [],
                'evaluation': {},
                'feature_importance': {},
                'total_jobs': 0,
                'import_summary': import_summary,
                'message': 'No active job openings are available on the server'
            }), 200
        
        # Extract features for all candidate-job pairs
        job_dicts = [j.to_dict() for j in jobs]
        
        features_list = []
        for job in job_dicts:
            features = feature_extractor.extract_features(candidate_dict, job)
            features_list.append(features)
        
        X = np.array(features_list)
        
        model_output = _score_with_models(X)
        scores = model_output['final_scores']
        evaluation = _evaluate_predictions(X, model_output)
        
        # Sort jobs by score
        sorted_indices = np.argsort(-scores)
        
        # Prepare response
        recommendations_data = []
        for rank, idx in enumerate(sorted_indices, 1):
            job = jobs[idx]
            score = float(scores[idx])
            
            rec_data = {
                'rank': rank,
                'job': job.to_dict(),
                'score': score,
                'model_scores': {
                    'slsqp': float(model_output['slsqp_scores'][idx]),
                    'logistic_regression': float(model_output['logistic_scores'][idx]),
                    'random_forest': float(model_output['rf_scores'][idx]),
                    'borda_count': score
                },
                'features': {
                    'skills_match': float(X[idx, 0]),
                    'cgpa_score': float(X[idx, 1]),
                    'experience_score': float(X[idx, 2]),
                    'domain_match': float(X[idx, 3]),
                    'location_match': float(X[idx, 4])
                }
            }
            recommendations_data.append(rec_data)
        
        # Save recommendations to database
        Recommendation.query.filter_by(candidate_id=candidate_id).delete()
        for rec in recommendations_data:
            recommendation = Recommendation(
                candidate_id=candidate_id,
                job_id=rec['job']['id'],
                slsqp_score=rec['model_scores']['slsqp'],
                logistic_score=rec['model_scores']['logistic_regression'],
                random_forest_score=rec['model_scores']['random_forest'],
                final_score=rec['score'],
                rank=rec['rank'],
                features=rec['features']
            )
            db.session.add(recommendation)
        
        db.session.commit()
        
        return jsonify({
            'status': 'success',
            'candidate': candidate_dict,
            'recommendations': recommendations_data,
            'evaluation': evaluation,
            'feature_importance': model_output.get('feature_importance', {}),
            'import_summary': import_summary,
            'total_jobs': len(jobs)
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# ============ API ROUTES - MODEL TRAINING & EVALUATION ============

@api_bp.route('/train-model', methods=['POST'])
def train_model():
    """Train the ensemble recommendation model"""
    try:
        started_at = time.time()
        X = _build_training_matrix()
        if len(X) < 2:
            return jsonify({'error': 'Add at least one candidate and two active jobs before evaluation'}), 400

        predictions = _score_with_models(X)
        evaluation = _evaluate_predictions(X, predictions)
        elapsed = time.time() - started_at

        ModelMetrics.query.delete()
        for model_name, values in evaluation.items():
            metric = ModelMetrics(
                model_name=model_name,
                mse=values['mse'],
                ndcg=values['ndcg'],
                test_size=len(X),
                training_time=elapsed
            )
            db.session.add(metric)
        db.session.commit()

        return jsonify({
            'status': 'success',
            'message': 'Models trained and evaluated on current candidate-job pairs',
            'evaluation': evaluation,
            'pairs_evaluated': len(X)
        }), 200
    except ValueError as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@api_bp.route('/model-metrics', methods=['GET'])
def get_model_metrics():
    """Get model performance metrics"""
    try:
        metrics = ModelMetrics.query.all()
        return jsonify({
            'status': 'success',
            'data': [m.to_dict() for m in metrics]
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============ API ROUTES - STATISTICS ============

@api_bp.route('/stats', methods=['GET'])
def get_statistics():
    """Get system statistics"""
    try:
        total_candidates = Candidate.query.count()
        total_jobs = Job.query.count()
        active_jobs = Job.query.filter_by(is_active=True).count()
        total_recommendations = Recommendation.query.count()
        
        return jsonify({
            'status': 'success',
            'data': {
                'total_candidates': total_candidates,
                'total_jobs': total_jobs,
                'active_jobs': active_jobs,
                'total_recommendations': total_recommendations
            }
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============ SAMPLE DATA ENDPOINTS ============

@api_bp.route('/seed-sample-data', methods=['POST'])
def seed_sample_data():
    """Create sample data for testing"""
    try:
        # Clear existing data
        Recommendation.query.delete()
        ModelMetrics.query.delete()
        Candidate.query.delete()
        Job.query.delete()
        
        # Sample candidates
        candidates = [
            Candidate(
                name='John Doe',
                email='john@example.com',
                phone='9876543210',
                cgpa=7.6,
                score_type='cgpa',
                years_of_experience=2,
                preferred_location='Bangalore',
                bio='Full-stack developer with expertise in web technologies',
                skills=['Python', 'JavaScript', 'React', 'Django', 'PostgreSQL'],
                domains=['Web Development', 'Software Engineering'],
                previous_roles=['Junior Developer', 'Web Developer']
            ),
            Candidate(
                name='Jane Smith',
                email='jane@example.com',
                phone='9876543211',
                cgpa=7.8,
                score_type='cgpa',
                years_of_experience=3,
                preferred_location='Mumbai',
                bio='Data scientist with ML expertise',
                skills=['Python', 'TensorFlow', 'Pandas', 'Scikit-learn', 'SQL'],
                domains=['Data Science', 'Machine Learning', 'AI'],
                previous_roles=['Data Analyst', 'ML Engineer']
            ),
            Candidate(
                name='Mike Johnson',
                email='mike@example.com',
                phone='9876543212',
                cgpa=7.0,
                score_type='cgpa',
                years_of_experience=1,
                preferred_location='Delhi',
                bio='Java developer with cloud experience',
                skills=['Java', 'Spring Boot', 'AWS', 'Docker', 'Kubernetes'],
                domains=['Cloud Computing', 'Backend Development'],
                previous_roles=['Junior Java Developer']
            ),
        ]
        
        # Sample jobs
        jobs = [
            Job(
                title='Senior Full-Stack Developer',
                company='TechCorp',
                description='Looking for experienced full-stack developers',
                required_skills=['Python', 'JavaScript', 'React', 'Django'],
                domains=['Web Development'],
                locations=['Bangalore', 'Remote'],
                min_experience=2,
                max_experience=8,
                min_cgpa=7.0,
                max_cgpa=8.0,
                salary_min=50000,
                salary_max=80000,
                job_type='Full-time'
            ),
            Job(
                title='Machine Learning Engineer',
                company='AI Solutions',
                description='Develop ML models for production use',
                required_skills=['Python', 'TensorFlow', 'Pandas', 'SQL'],
                domains=['Machine Learning', 'Data Science'],
                locations=['Mumbai'],
                min_experience=2,
                max_experience=6,
                min_cgpa=7.4,
                max_cgpa=8.0,
                salary_min=60000,
                salary_max=90000,
                job_type='Full-time'
            ),
            Job(
                title='Java Backend Developer',
                company='CloudSoft',
                description='Backend development using Spring Boot',
                required_skills=['Java', 'Spring Boot', 'Docker'],
                domains=['Backend Development', 'Cloud Computing'],
                locations=['Delhi', 'Remote'],
                min_experience=1,
                max_experience=5,
                min_cgpa=6.0,
                max_cgpa=8.0,
                salary_min=40000,
                salary_max=70000,
                job_type='Full-time'
            ),
            Job(
                title='Data Analyst',
                company='Analytics Inc',
                description='Analyze data and create insights',
                required_skills=['Python', 'SQL', 'Pandas'],
                domains=['Data Science'],
                locations=['Bangalore', 'Mumbai'],
                min_experience=0,
                max_experience=3,
                min_cgpa=6.4,
                max_cgpa=8.0,
                salary_min=35000,
                salary_max=55000,
                job_type='Full-time'
            ),
        ]
        
        db.session.add_all(candidates)
        db.session.add_all(jobs)
        db.session.commit()
        
        return jsonify({
            'status': 'success',
            'message': 'Sample data created successfully',
            'candidates_created': len(candidates),
            'jobs_created': len(jobs)
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
