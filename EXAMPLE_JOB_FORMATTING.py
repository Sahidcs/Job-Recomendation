"""
EXAMPLE: Caul Group Job Posting - Properly Formatted
Demonstrates how unstructured job listings are structured in the system
"""

# ============ ORIGINAL UNSTRUCTURED POSTING ============
ORIGINAL_POSTING = """
Director of Revenue Systems and AI Automation (Offshore)
Caul Group - contract - LATAM

Source: Remotive - Open listing - Posted 2026-05-11T07:18:36

This search is open exclusively to candidates based in Latin America. 
Preference for Uruguay, Costa Rica, or Colombia. 

BACKGROUND CONTEXT 
Every department at Caul Group is generating AI and automation ideas faster than they can be built. 
This role turns those ideas into operational reality — and finds the ones nobody thought to ask about yet. 

You are not advising. You are not consulting. You own the systems layer of this business and make it faster, 
cleaner, and more profitable — auditing what we have, identifying what is broken, redundant, or missing, 
and building the infrastructure that fixes it permanently. This is a deeply technical, execution-focused role 
for someone who thinks in system connections.

When someone says "our Google LSA leads are not showing up correctly in Follow Up Boss," you trace the 
integration chain, find where the handoff failed, and build the fix. You do not wait to be asked.

Your primary collaborators: the Founder, the Broker in Charge, the Director of Marketing, and the 
Founder's Chief of Staff. The defining partnership is with the Director of Marketing. They own creative, 
campaigns, and the team. You own the infrastructure — attribution architecture, lead pipeline connections, 
systems tracking what works from first ad impression through closed transaction. They read the output. 
You build and tune the machine.

If you worked here last week, you might have:
- Scoped and deployed a Zapier integration between Follow Up Boss and ClickFunnels so new leads from 
  Ylopo automatically get tagged, assigned, and entered into the correct pipeline, eliminating the daily 
  manual lead routing the team was doing every morning and stopping revenue from falling through the cracks
  
- Built an automated coaching intelligence system that pulls agent call data from Follow Up Boss, breaks it 
  down by agent, and delivers a weekly report to each coach using Claude to analyze call patterns, flag 
  agents avoiding follow-ups, identify cold databases, and surface conversion gaps so coaches walk into 
  one-on-ones with data-backed talking points instead of guessing
  
- Created a Replit dashboard pulling listing data from Open to Close and Baserow so the Founder has 
  real-time visibility into active listings, pending transactions, and closed deals without digging 
  through three platforms
  
- Architected the full new agent onboarding automation, functioning as an HR system in a box, where a 
  signed agent triggers auto-generation of their 90-day drip campaign, onboarding checklist
"""


# ============ PROPERLY FORMATTED JOB ENTRY ============
FORMATTED_JOB = {
    "title": "Director of Revenue Systems and AI Automation (Offshore)",
    "company": "Caul Group",
    "description": """Every department at Caul Group is generating AI and automation ideas faster than they can be built. 
This role turns those ideas into operational reality. You own the systems layer of this business and make it faster, 
cleaner, and more profitable — auditing what we have, identifying what is broken, redundant, or missing, and building 
the infrastructure that fixes it permanently.

You are a deeply technical, execution-focused professional who thinks in system connections. When integration issues arise, 
you trace the chain, find where the handoff failed, and build the fix. You don't wait to be asked.

Your primary collaborators include the Founder, Broker in Charge, Director of Marketing, and Chief of Staff. You own the 
infrastructure layer: attribution architecture, lead pipeline connections, and systems that track what works from first ad 
impression through closed transaction.

Example responsibilities: Deploy Zapier integrations between Follow Up Boss and ClickFunnels, build automated coaching 
intelligence systems, create real-time dashboards for visibility across platforms, architect agent onboarding automation.""",
    
    "required_skills": [
        "Zapier",
        "Follow Up Boss",
        "ClickFunnels",
        "Ylopo",
        "Claude",
        "Python",
        "JavaScript",
        "API Integration",
        "REST API",
        "Automation"
    ],
    
    "domains": [
        "AI Automation",
        "Revenue Systems",
        "Systems Engineering",
        "Software Engineering",
        "Cloud Computing"
    ],
    
    "locations": [
        "LATAM",
        "Uruguay",
        "Costa Rica",
        "Colombia"
    ],
    
    "min_experience": 5,  # Director-level role
    "max_experience": 20,
    
    "min_cgpa": 3.0,  # Technical role, education matters but experience is key
    "max_cgpa": 4.0,
    
    "job_type": "Contract",
    
    "salary_min": None,  # Not specified in original posting
    "salary_max": None,
    
    "is_active": True
}


# ============ JSON FORMAT FOR API ============
FORMATTED_JOB_JSON = """{
  "title": "Director of Revenue Systems and AI Automation (Offshore)",
  "company": "Caul Group",
  "description": "Every department at Caul Group is generating AI and automation ideas faster than they can be built. This role turns those ideas into operational reality. You own the systems layer of this business and make it faster, cleaner, and more profitable.",
  "required_skills": [
    "Zapier",
    "Follow Up Boss",
    "ClickFunnels",
    "Ylopo",
    "Claude",
    "Python",
    "JavaScript",
    "API Integration",
    "REST API",
    "Automation"
  ],
  "domains": [
    "AI Automation",
    "Revenue Systems",
    "Systems Engineering",
    "Software Engineering",
    "Cloud Computing"
  ],
  "locations": [
    "LATAM",
    "Uruguay",
    "Costa Rica",
    "Colombia"
  ],
  "min_experience": 5,
  "max_experience": 20,
  "min_cgpa": 3.0,
  "max_cgpa": 4.0,
  "job_type": "Contract",
  "salary_min": null,
  "salary_max": null,
  "is_active": true
}"""


# ============ CURL COMMAND TO ADD TO SYSTEM ============
CURL_COMMAND = """
curl -X POST http://localhost:5000/api/jobs \\
  -H "Content-Type: application/json" \\
  -d '{
    "title": "Director of Revenue Systems and AI Automation (Offshore)",
    "company": "Caul Group",
    "description": "Every department at Caul Group is generating AI and automation ideas faster than they can be built. This role turns those ideas into operational reality. You own the systems layer of this business and make it faster, cleaner, and more profitable — auditing what we have, identifying what is broken, redundant, or missing, and building the infrastructure that fixes it permanently.",
    "required_skills": ["Zapier", "Follow Up Boss", "ClickFunnels", "Ylopo", "Claude", "Python", "JavaScript", "API Integration", "REST API", "Automation"],
    "domains": ["AI Automation", "Revenue Systems", "Systems Engineering", "Software Engineering", "Cloud Computing"],
    "locations": ["LATAM", "Uruguay", "Costa Rica", "Colombia"],
    "min_experience": 5,
    "max_experience": 20,
    "min_cgpa": 3.0,
    "max_cgpa": 4.0,
    "job_type": "Contract"
  }'
"""


# ============ DATABASE RECORD ============
DATABASE_RECORD = """
INSERT INTO jobs (
  title, 
  company, 
  description, 
  required_skills, 
  domains, 
  locations, 
  min_experience, 
  max_experience, 
  min_cgpa, 
  max_cgpa, 
  job_type, 
  is_active, 
  created_at
) VALUES (
  'Director of Revenue Systems and AI Automation (Offshore)',
  'Caul Group',
  'Every department at Caul Group is generating AI and automation ideas faster than they can be built...',
  '["Zapier", "Follow Up Boss", "ClickFunnels", "Ylopo", "Claude", "Python", "JavaScript", "API Integration", "REST API", "Automation"]',
  '["AI Automation", "Revenue Systems", "Systems Engineering", "Software Engineering", "Cloud Computing"]',
  '["LATAM", "Uruguay", "Costa Rica", "Colombia"]',
  5,
  20,
  3.0,
  4.0,
  'Contract',
  1,
  datetime.now()
);
"""


# ============ MATCHING CANDIDATES ============
"""
This job would be matched to candidates with:

High Priority Matches:
✓ Experience with Zapier, API integration, or automation platforms
✓ Background in revenue ops, systems integration, or devops
✓ Python or JavaScript skills for custom integrations
✓ Experience building internal tools or dashboards
✓ Location: Uruguay, Costa Rica, or Colombia preferred

Medium Priority Matches:
✓ General software engineering background
✓ Cloud infrastructure experience (AWS, Azure, GCP)
✓ Business process automation experience
✓ CRM system experience

Low Priority Matches:
✓ Any software engineering background
✓ Willingness to learn required platforms
✓ Based in Latin America but different location
"""


# ============ FEATURE EXTRACTION FOR SCORING ============
def example_feature_extraction():
    """
    Example of how the system would score a candidate for this job
    """
    
    candidate_profile = {
        "name": "Carlos Martinez",
        "cgpa": 3.7,
        "years_of_experience": 7,
        "preferred_location": "Uruguay",
        "skills": ["Python", "JavaScript", "REST API", "Zapier", "Docker", "PostgreSQL"],
        "domains": ["AI Automation", "Systems Engineering", "Cloud Computing"],
        "previous_roles": ["DevOps Engineer", "Automation Specialist", "Systems Architect"]
    }
    
    job = FORMATTED_JOB
    
    # Feature scores would be calculated as:
    features = {
        "skills_match": 0.85,  # 6 of 10 required skills match
        "cgpa_score": 0.80,    # 3.7 CGPA for director-level role with 3.0 minimum
        "experience_score": 0.75,  # 7 years in range of 5-20
        "domain_match": 0.90,  # All 3 candidate domains in job domains
        "location_match": 1.0   # Preferred location matches (Uruguay)
    }
    
    # Ensemble model would combine these features
    final_score = 0.85  # Likely a very good match
    
    return {
        "candidate": candidate_profile,
        "job": job,
        "features": features,
        "final_match_score": final_score,
        "rank": 1,  # Top recommendation for this job
        "explanation": "Excellent match - has specific required skills (Zapier, Python, JavaScript), perfect location match, strong experience in AI automation and systems engineering, and CGPA above minimum requirement for role."
    }


if __name__ == "__main__":
    import json
    
    print("=" * 80)
    print("CAUL GROUP JOB - PROPER FORMATTING EXAMPLE")
    print("=" * 80)
    print()
    
    print("1. FORMATTED JOB ENTRY:")
    print("-" * 80)
    print(json.dumps(FORMATTED_JOB, indent=2))
    print()
    
    print("2. JSON FOR API:")
    print("-" * 80)
    print(FORMATTED_JOB_JSON)
    print()
    
    print("3. CURL COMMAND TO ADD:")
    print("-" * 80)
    print(CURL_COMMAND)
    print()
    
    print("4. EXAMPLE CANDIDATE MATCH:")
    print("-" * 80)
    match_example = example_feature_extraction()
    print(json.dumps(match_example, indent=2, default=str))
