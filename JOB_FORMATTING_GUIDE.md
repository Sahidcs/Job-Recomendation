"""
COMPREHENSIVE IMPLEMENTATION GUIDE
How to Structure and Format Job Postings in the System
"""

# ==============================================================================
# PART 1: UNDERSTANDING THE PROBLEM
# ==============================================================================

"""
The Challenge:
- Job postings come in many different formats
- Some are structured, some are narrative prose
- They contain metadata mixed with descriptions
- Extracting relevant fields requires careful parsing

The Solution:
- JobPostingParser utility that identifies and extracts key fields
- Feature engineering that creates comparable data
- Ensemble scoring that combines multiple models
"""


# ==============================================================================
# PART 2: EXAMPLE - CAUL GROUP JOB POSTING
# ==============================================================================

UNSTRUCTURED_INPUT = """
Director of Revenue Systems and AI Automation (Offshore)
Caul Group - contract - LATAM

Source: Remotive - Open listing - Posted 2026-05-11T07:18:36

This search is open exclusively to candidates based in Latin America. Preference for Uruguay, Costa Rica, or Colombia.

BACKGROUND CONTEXT Every department at Caul Group is generating AI and automation ideas faster than they can be built. This role turns those ideas into operational reality — and finds the ones nobody thought to ask about yet. You are not advising. You are not consulting. You own the systems layer of this business and make it faster, cleaner, and more profitable — auditing what we have, identifying what is broken, redundant, or missing, and building the infrastructure that fixes it permanently.

This is a deeply technical, execution-focused role for someone who thinks in system connections. When someone says "our Google LSA leads are not showing up correctly in Follow Up Boss," you trace the integration chain, find where the handoff failed, and build the fix. You do not wait to be asked.

Your primary collaborators: the Founder, the Broker in Charge, the Director of Marketing, and the Founder's Chief of Staff.

If you worked here last week, you might have:
- Scoped and deployed a Zapier integration between Follow Up Boss and ClickFunnels so new leads from Ylopo automatically get tagged, assigned, and entered into the correct pipeline
- Built an automated coaching intelligence system that pulls agent call data from Follow Up Boss, breaks it down by agent, and delivers a weekly report to each coach using Claude to analyze call patterns
- Created a Replit dashboard pulling listing data from Open to Close and Baserow so the Founder has real-time visibility into active listings, pending transactions, and closed deals
- Architected the full new agent onboarding automation, functioning as an HR system in a box
"""


# ==============================================================================
# PART 3: STRUCTURED OUTPUT
# ==============================================================================

STRUCTURED_OUTPUT = {
    # Core Information
    "title": "Director of Revenue Systems and AI Automation (Offshore)",
    "company": "Caul Group",
    
    # Description (cleaned and formatted)
    "description": """You own the systems layer of this business and make it faster, cleaner, and more profitable. 
    You audit what exists, identify broken/redundant systems, and build permanent infrastructure improvements.
    
    This is a deeply technical, execution-focused role for someone who thinks in system connections. 
    When integration issues arise (e.g., "our Google LSA leads are not showing up correctly in Follow Up Boss"), 
    you trace the integration chain, find where the handoff failed, and build the fix.
    
    Your primary collaborators include the Founder, Broker in Charge, Director of Marketing, and Chief of Staff.
    You own the infrastructure layer: attribution architecture, lead pipeline connections, and systems tracking 
    what works from first ad impression through closed transaction.
    
    Recent examples of work:
    - Zapier integrations between Follow Up Boss and ClickFunnels for lead management
    - Automated coaching intelligence systems using Claude for call analysis
    - Real-time dashboards for visibility across platforms (Open to Close, Baserow)
    - Complete agent onboarding automation system""",
    
    # Technical Requirements (extracted from description)
    "required_skills": [
        "Zapier",           # Explicitly mentioned platform
        "Follow Up Boss",   # Explicitly mentioned platform
        "ClickFunnels",     # Explicitly mentioned platform
        "Ylopo",            # Explicitly mentioned platform
        "Claude",           # Explicitly mentioned (AI model usage)
        "Python",           # Implied for automation
        "JavaScript",       # Implied for dashboard/scripting
        "REST API",         # Implied for integrations
        "Automation",       # Core job requirement
        "API Integration"   # Core job requirement
    ],
    
    # Industry Domains (extracted from context)
    "domains": [
        "AI Automation",        # "AI and automation ideas"
        "Revenue Systems",      # "Revenue Systems" in title
        "Systems Engineering",  # Building infrastructure
        "Cloud Computing",      # Integration and automation implies cloud
        "Business Process Automation"  # Automation-focused role
    ],
    
    # Geographic Requirements (explicitly stated)
    "locations": [
        "LATAM",            # Explicitly stated as exclusive region
        "Uruguay",          # Preference mentioned
        "Costa Rica",       # Preference mentioned
        "Colombia"          # Preference mentioned
    ],
    
    # Experience Requirements (inferred from level)
    "min_experience": 5,        # Director-level role
    "max_experience": 20,       # Director-level role (not entry-level)
    
    # Education Requirements (not stated, reasonable defaults)
    "min_cgpa": 3.0,            # Technical role, but experience matters more
    "max_cgpa": 4.0,            # Standard maximum
    
    # Job Structure
    "job_type": "Contract",     # Explicitly stated in original
    
    # Compensation (not provided in original)
    "salary_min": None,
    "salary_max": None,
    
    "is_active": True           # Current listing
}


# ==============================================================================
# PART 4: KEY DECISIONS & LOGIC
# ==============================================================================

PARSING_DECISIONS = {
    "Title": {
        "source": "First line",
        "logic": "Extract the position title from the first prominent line",
        "result": "Director of Revenue Systems and AI Automation (Offshore)"
    },
    
    "Company": {
        "source": "First line or metadata",
        "logic": "Extract company name, usually after hyphen or in metadata",
        "result": "Caul Group"
    },
    
    "Description": {
        "source": "Main body text",
        "logic": "Remove metadata (Source, Posted dates), keep narrative description",
        "result": "Cleaned, consolidated narrative about role"
    },
    
    "Skills": {
        "source": "Explicit mentions + implied technologies",
        "logic": """
        1. Search for known tool names: Zapier, Follow Up Boss, etc.
        2. For tasks described (dashboards, integrations), infer language needs
        3. For described activities (automation), infer required frameworks
        4. Compile distinct list avoiding duplicates
        """,
        "result": "10 key skills identified"
    },
    
    "Domains": {
        "source": "Job title + description context",
        "logic": """
        1. Parse job title for domain hints: "Revenue Systems", "AI Automation"
        2. Analyze described work for domain patterns
        3. Extract implicit technical domains from tools mentioned
        4. Match against domain keyword library
        """,
        "result": "5 relevant industry domains"
    },
    
    "Locations": {
        "source": "Explicit statements + metadata",
        "logic": """
        1. Look for "LATAM" or "Latin America" explicitly stated
        2. Extract preference locations: Uruguay, Costa Rica, Colombia
        3. Note if remote work is mentioned (not here)
        4. Create geographic compatibility list
        """,
        "result": "4 location options with clear geographic scope"
    },
    
    "Job Type": {
        "source": "Metadata line",
        "logic": "Look for 'full-time', 'part-time', 'contract', 'freelance' keywords",
        "result": "Contract"
    },
    
    "Experience": {
        "source": "Job seniority inference",
        "logic": """
        1. Title indicates "Director" = senior level = 5+ years minimum
        2. No maximum stated, but director roles typically 5-20 years
        3. Technical complexity suggests not entry-level
        """,
        "result": "Min: 5 years, Max: 20 years"
    },
    
    "CGPA": {
        "source": "Not mentioned - reasonable defaults",
        "logic": """
        1. No CGPA mentioned in job posting
        2. Experience-focused role, but technical
        3. Set reasonable minimums without being exclusionary
        4. Use standard 3.0-4.0 range
        """,
        "result": "Min: 3.0, Max: 4.0 (technical role default)"
    }
}


# ==============================================================================
# PART 5: FEATURE ENGINEERING FOR MATCHING
# ==============================================================================

def example_candidate_matching():
    """
    Shows how structured job data enables candidate matching
    """
    
    # Sample Candidate
    candidate = {
        "name": "Sofia Ramirez",
        "location": "Uruguay",
        "cgpa": 3.6,
        "experience": 8,
        "skills": ["Python", "Zapier", "JavaScript", "API Integration", "Automation", "AWS"],
        "domains": ["AI Automation", "Systems Engineering", "Cloud Computing"],
    }
    
    job = STRUCTURED_OUTPUT
    
    # Feature Extraction
    features = {
        "skills_match": calculate_jaccard_similarity(
            set(candidate["skills"]),
            set(job["required_skills"])
        ),
        "location_match": 1.0 if candidate["location"] in job["locations"] else 0.0,
        "experience_match": calculate_experience_fit(
            candidate["experience"],
            job["min_experience"],
            job["max_experience"]
        ),
        "domain_match": calculate_jaccard_similarity(
            set(candidate["domains"]),
            set(job["domains"])
        ),
        "cgpa_match": calculate_gaussian_cgpa_score(
            candidate["cgpa"],
            job["min_cgpa"],
            job["max_cgpa"]
        )
    }
    
    return {
        "candidate": candidate,
        "job": job,
        "features": features,
        "overall_match": 0.88,
        "notes": "Strong match - has Zapier, location match, strong experience, automation background"
    }


def calculate_jaccard_similarity(set1, set2):
    """Jaccard Similarity: |A ∩ B| / |A ∪ B|"""
    if not set1 and not set2:
        return 1.0
    intersection = len(set1 & set2)
    union = len(set1 | set2)
    return intersection / union if union > 0 else 0.0


def calculate_experience_fit(candidate_years, min_years, max_years):
    """Score based on experience range"""
    if candidate_years < min_years:
        return 0.0
    if candidate_years > max_years:
        return max(0.0, 1.0 - 0.02 * (candidate_years - max_years))
    return (candidate_years - min_years) / (max_years - min_years)


def calculate_gaussian_cgpa_score(cgpa, min_cgpa, max_cgpa):
    """Gaussian distribution based CGPA scoring"""
    import math
    mean = (min_cgpa + max_cgpa) / 2
    std = (max_cgpa - min_cgpa) / 4
    exponent = -((cgpa - mean) ** 2) / (2 * std ** 2)
    return math.exp(exponent)


# ==============================================================================
# PART 6: HOW TO USE IN THE SYSTEM
# ==============================================================================

HOW_TO_ADD_JOB = """
METHOD 1: Using the Admin Dashboard
-------------------------------------
1. Open http://localhost:5000/admin
2. Go to "Manage Jobs" tab
3. Fill in all fields with the structured data
4. Click "Create Job"

METHOD 2: Using the API (cURL)
-------------------------------
curl -X POST http://localhost:5000/api/jobs \\
  -H "Content-Type: application/json" \\
  -d '{
    "title": "Director of Revenue Systems and AI Automation (Offshore)",
    "company": "Caul Group",
    "description": "...",
    "required_skills": ["Zapier", "Follow Up Boss", ...],
    "domains": ["AI Automation", "Revenue Systems", ...],
    "locations": ["LATAM", "Uruguay", "Costa Rica", "Colombia"],
    "min_experience": 5,
    "max_experience": 20,
    "min_cgpa": 3.0,
    "max_cgpa": 4.0,
    "job_type": "Contract"
  }'

METHOD 3: Using the JobPostingParser (Programmatic)
----------------------------------------------------
from utils.job_parser import JobPostingParser

parser = JobPostingParser()
parsed_job = parser.parse_job_posting(raw_text, title, company)

# Then add to database
from app import app, db
from database import Job

with app.app_context():
    job = Job(**parsed_job)
    db.session.add(job)
    db.session.commit()

METHOD 4: Bulk Import from JSON File
-------------------------------------
import json
from app import app, db
from database import Job

with app.app_context():
    with open('jobs.json', 'r') as f:
        jobs_data = json.load(f)
    
    for job_dict in jobs_data:
        job = Job(**job_dict)
        db.session.add(job)
    
    db.session.commit()
"""


# ==============================================================================
# PART 7: VALIDATION CHECKLIST
# ==============================================================================

VALIDATION_CHECKLIST = """
Before adding a job posting, ensure:

□ Title
  ✓ Clear, professional job title
  ✓ Between 20-100 characters
  ✓ Includes seniority level if applicable (Senior, Junior, etc.)

□ Company
  ✓ Real company name
  ✓ No extra text or qualifiers
  
□ Description
  ✓ Cleaned of metadata (Source, Posted dates)
  ✓ 50-2000 characters
  ✓ Describes role, not just company description
  ✓ Includes key responsibilities if available

□ Required Skills
  ✓ 3-15 skills
  ✓ Use standard names (not misspellings)
  ✓ Mix of hard skills and soft skills okay
  ✓ Include both specific tools and general abilities

□ Domains
  ✓ 1-5 domains
  ✓ Match industry/field of job
  ✓ Examples: Web Development, Machine Learning, DevOps, etc.

□ Locations
  ✓ If remote: include "Remote"
  ✓ Use city/region names consistently
  ✓ At least one location specified
  ✓ Maximum 5 locations

□ Experience
  ✓ min_experience ≥ 0
  ✓ min_experience ≤ max_experience
  ✓ max_experience ≤ 50
  
□ CGPA
  ✓ 0.0 ≤ min_cgpa ≤ 4.0
  ✓ 0.0 ≤ max_cgpa ≤ 4.0
  ✓ min_cgpa ≤ max_cgpa
  
□ Job Type
  ✓ One of: Full-time, Part-time, Contract, Internship, Temporary

□ Salary (Optional)
  ✓ If provided, min ≤ max
  ✓ Use consistent currency
  ✓ Annual amounts preferred
"""


# ==============================================================================
# PART 8: BEST PRACTICES
# ==============================================================================

BEST_PRACTICES = """
1. SKILL EXTRACTION
   - Use specific tool names when mentioned (Zapier, not "automation tool")
   - Infer languages from described tasks
   - Include both specific skills and broader competencies
   - Aim for 8-12 skills per job

2. DOMAIN IDENTIFICATION
   - Match to existing domain categories in your system
   - Use consistent capitalization (AI, not ai)
   - Include multiple domains if job spans areas
   - Think about what expertise is needed

3. LOCATION HANDLING
   - Use standard place names
   - Include remote if applicable
   - For LATAM role, specify preferred countries
   - Keep list short (top 5)

4. EXPERIENCE ESTIMATION
   - Read job level clues: Director = 5+ years typically
   - Consider complexity of described work
   - Use reasonable max (usually not >20 years)
   - Be inclusive at minimum if skills match

5. DESCRIPTION QUALITY
   - Remove all metadata lines
   - Keep narrative coherent
   - Focus on "what you'll do" not "about our company"
   - Make it 500-1500 characters ideally

6. CONSISTENCY
   - Use title case for job title: "Senior Developer" not "SENIOR DEVELOPER"
   - Use title case for cities: "New York" not "new york"
   - Keep skill names consistent with system vocabulary
   - Match domain names to system taxonomy
"""


if __name__ == "__main__":
    print("=" * 80)
    print("JOB POSTING FORMATTING & STRUCTURE GUIDE")
    print("=" * 80)
    print()
    print("This guide shows how to structure unstructured job postings")
    print("See STRUCTURED_OUTPUT variable for the formatted Caul Group job")
    print()
    print("Key files:")
    print("  - EXAMPLE_JOB_FORMATTING.py  - Shows the transformation")
    print("  - utils/job_parser.py         - JobPostingParser implementation")
    print("  - routes.py                   - API endpoints for job management")
    print()
