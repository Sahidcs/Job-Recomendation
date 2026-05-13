"""
README - Job Recommendation System Documentation
"""

# Job Recommendation System - Complete Setup Guide

## Project Overview

This is an AI-driven job recommendation system that matches students with jobs using advanced machine learning techniques. The system implements:

1. **Three Scoring Models:**
   - **SLSQP Optimization**: Constrained Sequential Least Squares Programming
   - **Logistic Regression**: Probabilistic compatibility model
   - **Random Forest**: Non-linear Learning-to-Rank model

2. **Rank Aggregation**: Borda Count method to combine all models

3. **Feature Engineering:**
   - Gaussian-based CGPA scoring
   - Jaccard Similarity for skills matching
   - Location preference matching
   - Experience-based scoring
   - Domain expertise matching

4. **Evaluation Metrics**: MSE and NDCG

## Project Structure

```
college-project/
├── backend/
│   ├── app.py                 # Flask application
│   ├── config.py              # Configuration settings
│   ├── database.py            # Database models
│   ├── requirements.txt        # Python dependencies
│   ├── routes.py              # API endpoints
│   ├── models/
│   │   └── scoring_models.py  # ML models
│   └── utils/
│       ├── features.py        # Feature extraction
│       ├── metrics.py         # Evaluation metrics
│       └── job_parser.py      # Job posting parser
└── frontend/
    ├── templates/
    │   ├── index.html         # Home page
    │   ├── profile.html       # Candidate profile
    │   ├── recommendations.html # Recommendations
    │   └── admin.html         # Admin dashboard
    └── static/
        ├── css/
        │   └── style.css      # Styles
        └── js/
            ├── main.js        # Global functions
            ├── profile.js     # Profile page logic
            ├── recommendations.js
            └── admin.js       # Admin dashboard logic
```

## Setup Instructions

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Run the Application

```bash
python app.py
```

The application will start on `http://localhost:5000`

### 3. Access the Application

- **Home**: http://localhost:5000/
- **Profile**: http://localhost:5000/profile
- **Recommendations**: http://localhost:5000/recommendations
- **Admin**: http://localhost:5000/admin

## API Endpoints

### Candidates
- `GET /api/candidates` - Get all candidates
- `GET /api/candidates/<id>` - Get specific candidate
- `POST /api/candidates` - Create candidate
- `PUT /api/candidates/<id>` - Update candidate
- `DELETE /api/candidates/<id>` - Delete candidate

### Jobs
- `GET /api/jobs` - Get all jobs
- `GET /api/jobs/<id>` - Get specific job
- `POST /api/jobs` - Create job
- `PUT /api/jobs/<id>` - Update job
- `DELETE /api/jobs/<id>` - Delete job

### Recommendations
- `GET /api/recommendations/<candidate_id>` - Get recommendations

### Admin
- `POST /api/seed-sample-data` - Load sample data
- `GET /api/stats` - Get statistics

## Database Schema

### Candidate Table
- id, name, email, phone
- cgpa, years_of_experience
- preferred_location, bio
- skills (JSON), domains (JSON), previous_roles (JSON)

### Job Table
- id, title, company, description
- required_skills (JSON), domains (JSON), locations (JSON)
- min_experience, max_experience, min_cgpa, max_cgpa
- salary_min, salary_max, job_type, is_active

### Recommendation Table
- id, candidate_id, job_id
- slsqp_score, logistic_score, random_forest_score
- final_score, rank
- features (JSON)

## Feature Extraction

### 1. Gaussian-based CGPA Scoring
Maps CGPA to a score using Gaussian distribution based on job requirements.

### 2. Jaccard Similarity
Measures skill overlap: `|A ∩ B| / |A ∪ B|`

### 3. Experience Scoring
Evaluates years of experience against job requirements.

### 4. Location Matching
Checks candidate location preferences against job locations.

### 5. Domain Matching
Measures industry/domain expertise alignment.

## Model Training and Evaluation

### Training Data Format
```python
X = np.array([
    [skills_match, cgpa_score, experience, domain_match, location_match],
    ...
])
y = np.array([0.8, 0.7, 0.9, ...])  # Suitability scores
```

### Evaluation Metrics

**MSE (Mean Squared Error)**
- Measures prediction accuracy
- Lower is better

**NDCG (Normalized Discounted Cumulative Gain)**
- Measures ranking quality
- Range: 0 to 1 (higher is better)

## Usage Examples

### 1. Create a Candidate

```bash
curl -X POST http://localhost:5000/api/candidates \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john@example.com",
    "cgpa": 3.8,
    "years_of_experience": 2,
    "preferred_location": "Bangalore",
    "skills": ["Python", "JavaScript", "React"],
    "domains": ["Web Development", "Machine Learning"],
    "previous_roles": ["Junior Developer"]
  }'
```

### 2. Create a Job

```bash
curl -X POST http://localhost:5000/api/jobs \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Senior Full-Stack Developer",
    "company": "TechCorp",
    "description": "Looking for experienced developers",
    "required_skills": ["Python", "JavaScript", "React"],
    "domains": ["Web Development"],
    "locations": ["Bangalore", "Remote"],
    "min_experience": 2,
    "max_experience": 8,
    "min_cgpa": 3.5,
    "max_cgpa": 4.0,
    "job_type": "Full-time"
  }'
```

### 3. Get Recommendations

```bash
curl http://localhost:5000/api/recommendations/1
```

## Job Posting Parser

The system includes a `JobPostingParser` utility to convert unstructured job postings into properly formatted entries.

### Usage

```python
from utils.job_parser import JobPostingParser

parser = JobPostingParser()
formatted_job = parser.parse_job_posting(raw_text, title, company)
```

### Features
- Extracts skills from text
- Identifies industry domains
- Extracts locations and job type
- Parses experience requirements
- Identifies salary information

## Frontend Features

### Home Page
- Overview of the system
- Feature highlights
- Model descriptions

### Profile Page
- Create new candidate profile
- View existing candidates
- Edit/delete profiles

### Recommendations Page
- Select candidate
- View personalized job recommendations
- See match scores and breakdown
- Display job details ranked by relevance

### Admin Dashboard
- View statistics (candidates, jobs, recommendations)
- Create/manage job postings
- View candidate list
- Load sample data for testing

## Performance Optimization

1. **Feature Caching**: Cache extracted features
2. **Batch Processing**: Process multiple candidates at once
3. **Model Persistence**: Save/load trained models
4. **Indexing**: Database indexes on frequently queried fields

## Future Enhancements

1. **Real-time Model Training**: Train models on historical data
2. **Advanced Analytics**: Detailed performance dashboards
3. **User Authentication**: Secure access with login
4. **Email Notifications**: Alert candidates about new matches
5. **Feedback Loop**: Learn from user interactions
6. **Mobile App**: Native mobile application
7. **API Rate Limiting**: Prevent abuse
8. **Webhook Support**: Real-time integrations

## Troubleshooting

### Database Issues
```bash
# Reset database
rm job_recommendation.db
python app.py
```

### Module Not Found
```bash
pip install -r requirements.txt
```

### Port Already in Use
```bash
# Use different port
python app.py --port 5001
```

## Support

For issues or questions, refer to the documentation or contact the development team.

## License

This project is developed for educational purposes.
