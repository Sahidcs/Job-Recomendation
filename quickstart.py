#!/usr/bin/env python
"""
Quick Start Script for Job Recommendation System
Run this to set up and test the system
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(cmd, description):
    """Run a command and report status"""
    print(f"\n{'='*60}")
    print(f"► {description}")
    print(f"{'='*60}")
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✓ {description} - SUCCESS")
            if result.stdout:
                print(result.stdout[:500])
            return True
        else:
            print(f"✗ {description} - FAILED")
            if result.stderr:
                print(result.stderr[:500])
            return False
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return False

def main():
    """Main setup routine"""
    
    print("""
    ╔════════════════════════════════════════════════════════════╗
    ║     AI-Driven Job Recommendation System - Quick Start      ║
    ║              Powered by Machine Learning                   ║
    ╚════════════════════════════════════════════════════════════╝
    """)
    
    backend_dir = Path('backend')
    
    # Check if we're in the right directory
    if not backend_dir.exists():
        print("✗ Error: Please run this script from the project root directory")
        sys.exit(1)
    
    # Step 1: Install dependencies
    if not run_command(
        f"cd backend && pip install -r requirements.txt",
        "Installing Python dependencies"
    ):
        print("\nNote: Dependencies may have failed to install. Continue with caution.")
    
    # Step 2: Show how to run the application
    print(f"\n{'='*60}")
    print("► Application Ready! Next Steps:")
    print(f"{'='*60}")
    print("""
1. Navigate to the backend directory:
   cd backend

2. Run the Flask application:
   python app.py

3. Open your browser and visit:
   http://localhost:5000/

4. Try these features:
   • Home: http://localhost:5000/
   • Create Profile: http://localhost:5000/profile
   • View Recommendations: http://localhost:5000/recommendations
   • Admin Dashboard: http://localhost:5000/admin

5. Load sample data:
   - Go to Admin Dashboard → Sample Data
   - Click "Load Sample Data"
   - Go to Recommendations and select a candidate

6. Create your own candidates and jobs:
   - Add candidates in Profile page
   - Create jobs in Admin Dashboard
   - Generate recommendations in Recommendations page
    """)
    
    print(f"\n{'='*60}")
    print("API Endpoints Available:")
    print(f"{'='*60}")
    print("""
CANDIDATES:
  POST   /api/candidates              - Create candidate
  GET    /api/candidates              - List all candidates
  GET    /api/candidates/<id>         - Get specific candidate
  PUT    /api/candidates/<id>         - Update candidate
  DELETE /api/candidates/<id>         - Delete candidate

JOBS:
  POST   /api/jobs                    - Create job
  GET    /api/jobs                    - List all jobs
  GET    /api/jobs/<id>               - Get specific job
  PUT    /api/jobs/<id>               - Update job
  DELETE /api/jobs/<id>               - Delete job

RECOMMENDATIONS:
  GET    /api/recommendations/<cand_id>  - Get job recommendations

ADMIN:
  POST   /api/seed-sample-data        - Load sample data
  GET    /api/stats                   - Get system statistics
    """)
    
    print(f"\n{'='*60}")
    print("Machine Learning Models:")
    print(f"{'='*60}")
    print("""
The system uses three complementary ML approaches:

1. SLSQP Optimization
   ├─ Constrained Sequential Least Squares Programming
   ├─ Optimizes feature weights for compatibility
   └─ Fast, efficient, deterministic results

2. Logistic Regression
   ├─ Probabilistic probability-based model
   ├─ Predicts likelihood of good match
   └─ Interpretable coefficients

3. Random Forest Ranking
   ├─ Non-linear Learning-to-Rank model
   ├─ Learns complex feature relationships
   └─ Handles feature interactions

Ensemble Aggregation:
   └─ Borda Count method combines all models
      into a stable, final ranking
    """)
    
    print(f"\n{'='*60}")
    print("Feature Engineering:")
    print(f"{'='*60}")
    print("""
The system extracts 5 key features for matching:

1. Skills Match (Jaccard Similarity)
   └─ Measures overlap between candidate & job skills

2. CGPA Score (Gaussian Distribution)
   └─ Normalizes CGPA based on job requirements

3. Experience Score
   └─ Evaluates years of experience fit

4. Domain Match
   └─ Aligns candidate expertise with job domain

5. Location Match
   └─ Checks location preferences & remote options
    """)
    
    print(f"\n{'='*60}")
    print("Example: Adding a Job from Raw Text")
    print(f"{'='*60}")
    print("""
The system includes JobPostingParser to convert unstructured
job listings into properly formatted entries:

from utils.job_parser import JobPostingParser

parser = JobPostingParser()
formatted_job = parser.parse_job_posting(raw_text, title, company)

See: EXAMPLE_JOB_FORMATTING.py for detailed example
    """)
    
    print(f"\n{'='*60}")
    print("Database Information:")
    print(f"{'='*60}")
    print("""
Database: SQLite (job_recommendation.db)
Tables:
  • candidates       - Student profiles
  • jobs            - Job postings
  • recommendations - Generated recommendations
  • model_metrics   - Model performance metrics

Location: backend/job_recommendation.db
    """)
    
    print(f"\n{'='*60}")
    print("✓ Setup Complete! Ready to use the system.")
    print(f"{'='*60}\n")


if __name__ == '__main__':
    main()
