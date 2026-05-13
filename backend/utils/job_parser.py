"""
Job Posting Parser and Formatter
Converts unstructured job listings into properly formatted job entries
"""

from typing import Dict, List, Optional
import json
import re
from datetime import datetime


class JobPostingParser:
    """
    Parses unstructured job postings and converts them to proper format
    """
    
    def __init__(self):
        self.skill_keywords = {
            'Python', 'JavaScript', 'Java', 'C#', 'C++', 'Go', 'Rust', 'Ruby', 'PHP',
            'React', 'Vue', 'Angular', 'Node.js', 'Django', 'Flask', 'Spring Boot',
            'PostgreSQL', 'MySQL', 'MongoDB', 'Redis', 'Docker', 'Kubernetes',
            'AWS', 'Azure', 'GCP', 'Zapier', 'ClickFunnels', 'Slack', 'Stripe',
            'TensorFlow', 'PyTorch', 'Scikit-learn', 'Pandas', 'NumPy',
            'Machine Learning', 'AI', 'Deep Learning', 'NLP', 'Computer Vision',
            'REST API', 'GraphQL', 'SQL', 'NoSQL', 'DevOps', 'CI/CD', 'Git',
            'Linux', 'Windows', 'MacOS', 'Agile', 'Scrum', 'Jira'
        }
        
        self.domain_keywords = {
            'Web Development': ['web', 'frontend', 'backend', 'full-stack', 'fullstack'],
            'Data Science': ['data science', 'data analyst', 'analytics', 'insights'],
            'Machine Learning': ['machine learning', 'ml', 'ai', 'deep learning', 'neural'],
            'Cloud Computing': ['cloud', 'aws', 'azure', 'gcp', 'kubernetes', 'docker'],
            'DevOps': ['devops', 'infrastructure', 'deployment', 'automation'],
            'Mobile Development': ['mobile', 'ios', 'android', 'react native', 'flutter'],
            'AI Automation': ['automation', 'ai', 'intelligent', 'workflow'],
            'Systems Engineering': ['systems', 'architecture', 'infrastructure', 'integration'],
            'Software Engineering': ['software', 'engineering', 'development', 'development'],
            'Revenue Systems': ['revenue', 'sales', 'crm', 'pipeline', 'lead generation']
        }
    
    def parse_job_posting(self, raw_text: str, 
                         title: Optional[str] = None,
                         company: Optional[str] = None) -> Dict:
        """
        Parse unstructured job posting text
        
        Args:
            raw_text: Raw job posting text
            title: Job title (if already known)
            company: Company name (if already known)
            
        Returns:
            Properly formatted job dictionary
        """
        job_data = {
            'title': title or self._extract_title(raw_text),
            'company': company or self._extract_company(raw_text),
            'description': self._extract_description(raw_text),
            'required_skills': self._extract_skills(raw_text),
            'domains': self._extract_domains(raw_text),
            'locations': self._extract_locations(raw_text),
            'job_type': self._extract_job_type(raw_text),
            'min_experience': self._extract_min_experience(raw_text),
            'max_experience': self._extract_max_experience(raw_text),
            'min_cgpa': self._extract_min_cgpa(raw_text),
            'max_cgpa': self._extract_max_cgpa(raw_text),
            'salary_min': self._extract_salary_min(raw_text),
            'salary_max': self._extract_salary_max(raw_text),
            'is_active': True
        }
        
        return {k: v for k, v in job_data.items() if v is not None}
    
    def _extract_title(self, text: str) -> str:
        """Extract job title"""
        lines = text.split('\n')
        for line in lines[:5]:  # Check first 5 lines
            line = line.strip()
            if len(line) > 10 and len(line) < 200 and not line.endswith(':'):
                # Common title patterns
                if any(keyword in line.lower() for keyword in 
                       ['director', 'manager', 'engineer', 'developer', 'analyst', 
                        'specialist', 'coordinator', 'lead', 'senior', 'junior',
                        'architect', 'officer', 'chief', 'head']):
                    return line
        
        return "Untitled Position"
    
    def _extract_company(self, text: str) -> Optional[str]:
        """Extract company name"""
        # Look for "Company:" pattern
        company_pattern = r'Company[\s:-]+([A-Za-z0-9\s&.,\-]+)'
        match = re.search(company_pattern, text, re.IGNORECASE)
        if match:
            return match.group(1).strip()
        
        # Try to find from "at" pattern
        at_pattern = r'at\s+([A-Z][A-Za-z0-9\s&.,\-]+?)(?:\s*-|$|\n)'
        match = re.search(at_pattern, text)
        if match:
            company = match.group(1).strip()
            if len(company) < 100:  # Reasonable company name length
                return company
        
        return None
    
    def _extract_description(self, text: str) -> str:
        """Extract main description"""
        # Remove metadata
        description = re.sub(r'Source:.*?\n', '', text, flags=re.IGNORECASE)
        description = re.sub(r'Posted.*?\n', '', description, flags=re.IGNORECASE)
        description = re.sub(r'Contract.*?\n', '', description, flags=re.IGNORECASE)
        
        # Take first 1000 chars of main content
        return description.strip()[:1000]
    
    def _extract_skills(self, text: str) -> List[str]:
        """Extract technical skills"""
        text_lower = text.lower()
        found_skills = set()
        
        for skill in self.skill_keywords:
            if skill.lower() in text_lower:
                found_skills.add(skill)
        
        # Look for skill lists in common patterns
        skill_pattern = r'(?:skills?|technologies?|tools?|expertise)[\s:]*([^.\n]+)'
        matches = re.findall(skill_pattern, text, re.IGNORECASE)
        for match in matches:
            # Split by comma and look for known skills
            parts = match.split(',')
            for part in parts:
                part_clean = part.strip().title()
                if part_clean in self.skill_keywords:
                    found_skills.add(part_clean)
        
        return sorted(list(found_skills))[:10]  # Top 10 skills
    
    def _extract_domains(self, text: str) -> List[str]:
        """Extract industry domains"""
        text_lower = text.lower()
        found_domains = []
        
        for domain, keywords in self.domain_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                found_domains.append(domain)
        
        return list(set(found_domains))  # Remove duplicates
    
    def _extract_locations(self, text: str) -> List[str]:
        """Extract job locations"""
        locations = set()
        
        # Common location patterns
        location_keywords = [
            'remote', 'virtual', 'work from home',
            'bangalore', 'delhi', 'mumbai', 'pune', 'hyderabad', 'kolkata',
            'new york', 'san francisco', 'los angeles', 'chicago', 'boston',
            'london', 'paris', 'berlin', 'toronto', 'vancouver',
            'latam', 'latin america', 'uruguay', 'costa rica', 'colombia',
            'mexico', 'brazil', 'argentina', 'chile'
        ]
        
        text_lower = text.lower()
        for location in location_keywords:
            if location in text_lower:
                # Capitalize appropriately
                if location.isupper() or location == 'latam':
                    locations.add(location.upper())
                else:
                    locations.add(location.title())
        
        # Look for location patterns
        location_pattern = r'(?:location|based in|located in)[\s:]*([^,.\n]+)'
        matches = re.findall(location_pattern, text, re.IGNORECASE)
        for match in matches:
            locations.add(match.strip().title())
        
        return sorted(list(locations))[:5]
    
    def _extract_job_type(self, text: str) -> Optional[str]:
        """Extract job type"""
        text_lower = text.lower()
        
        job_types = {
            'full-time': 'Full-time',
            'fulltime': 'Full-time',
            'part-time': 'Part-time',
            'parttime': 'Part-time',
            'contract': 'Contract',
            'freelance': 'Contract',
            'internship': 'Internship',
            'temporary': 'Temporary'
        }
        
        for pattern, job_type in job_types.items():
            if pattern in text_lower:
                return job_type
        
        return 'Full-time'  # Default
    
    def _extract_min_experience(self, text: str) -> Optional[int]:
        """Extract minimum years of experience"""
        # Look for patterns like "2+ years", "at least 2 years"
        pattern = r'(?:at least|minimum|>=|>)\s*(\d+)\s*(?:year|yr)'
        matches = re.findall(pattern, text, re.IGNORECASE)
        
        if matches:
            return int(matches[0])
        
        # Try to find first experience mention
        pattern = r'(\d+)\s*(?:year|yr)s?\s*(?:of experience|experience|exp)'
        matches = re.findall(pattern, text, re.IGNORECASE)
        if matches:
            return int(matches[0])
        
        return None
    
    def _extract_max_experience(self, text: str) -> Optional[int]:
        """Extract maximum years of experience"""
        # Look for patterns like "up to 10 years", "5-10 years"
        pattern = r'(?:up to|maximum|<=|<)\s*(\d+)\s*(?:year|yr)'
        matches = re.findall(pattern, text, re.IGNORECASE)
        
        if matches:
            return int(matches[0])
        
        # Try range pattern "2-5 years"
        pattern = r'(\d+)\s*-\s*(\d+)\s*(?:year|yr)'
        matches = re.findall(pattern, text, re.IGNORECASE)
        if matches:
            return int(matches[0][1])  # Take second number
        
        return 15  # Default max
    
    def _extract_min_cgpa(self, text: str) -> Optional[float]:
        """Extract minimum CGPA"""
        # Look for GPA/CGPA patterns
        pattern = r'(?:gpa|cgpa)[\s:]*(\d+\.\d+|\d+)'
        matches = re.findall(pattern, text, re.IGNORECASE)
        
        if matches:
            cgpa = float(matches[0])
            return cgpa if cgpa <= 4.0 else cgpa / 100
        
        return None
    
    def _extract_max_cgpa(self, text: str) -> Optional[float]:
        """Extract maximum CGPA (typically 4.0)"""
        return 4.0  # Standard maximum
    
    def _extract_salary_min(self, text: str) -> Optional[float]:
        """Extract minimum salary"""
        # Look for salary patterns
        pattern = r'(?:\$|USD|INR|rupees?)\s*(\d+(?:,\d+)*(?:\.\d+)?)\s*k?'
        matches = re.findall(pattern, text, re.IGNORECASE)
        
        if matches:
            try:
                salary_str = matches[0].replace(',', '')
                salary = float(salary_str)
                # If it ends with 'k', it's in thousands
                if 'k' in text[text.find(matches[0]):text.find(matches[0]) + 20].lower():
                    salary *= 1000
                return salary
            except ValueError:
                pass
        
        return None
    
    def _extract_salary_max(self, text: str) -> Optional[float]:
        """Extract maximum salary"""
        # Look for salary ranges
        pattern = r'(?:\$|USD|INR|rupees?)\s*(\d+(?:,\d+)*(?:\.\d+)?)\s*k?\s*(?:-|to)\s*(\d+(?:,\d+)*(?:\.\d+)?)\s*k?'
        matches = re.findall(pattern, text, re.IGNORECASE)
        
        if matches:
            try:
                salary_str = matches[0][1].replace(',', '')
                salary = float(salary_str)
                if 'k' in text:
                    salary *= 1000
                return salary
            except (ValueError, IndexError):
                pass
        
        return None


# Example usage
def format_caul_group_job():
    """
    Format the Caul Group job posting as example
    """
    raw_posting = """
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
    
    When someone says "our Google LSA leads are not showing up correctly in Follow Up Boss," 
    you trace the integration chain, find where the handoff failed, and build the fix. You do not wait to be asked.
    
    Your primary collaborators: the Founder, the Broker in Charge, the Director of Marketing, 
    and the Founder's Chief of Staff. The defining partnership is with the Director of Marketing.
    
    REQUIRED SKILLS:
    - Zapier integration and automation
    - Follow Up Boss platform
    - ClickFunnels
    - Ylopo
    - Claude API
    - API integration and REST
    - System architecture
    - Python automation
    - JavaScript/Node.js
    """
    
    parser = JobPostingParser()
    formatted_job = parser.parse_job_posting(
        raw_posting,
        title="Director of Revenue Systems and AI Automation (Offshore)",
        company="Caul Group"
    )
    
    return formatted_job


if __name__ == '__main__':
    parser = JobPostingParser()
    example_job = format_caul_group_job()
    print(json.dumps(example_job, indent=2))
