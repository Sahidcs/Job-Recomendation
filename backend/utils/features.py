"""
Feature Engineering Module
Implements:
1. Gaussian-based CGPA scoring
2. Jaccard Similarity for skills matching
3. Location preference matching
4. Experience-based scoring
"""

import numpy as np
from typing import List, Set, Dict, Tuple
from math import exp, sqrt, pi


class CGPAScoring:
    """
    Gaussian-based CGPA Scoring
    Maps CGPA values to a normalized score using Gaussian distribution
    """
    
    def __init__(self, mean=6.0, std=1.0, min_cgpa=0.0, max_cgpa=8.0):
        """
        Initialize CGPA scoring
        
        Args:
            mean: Mean of Gaussian (target CGPA)
            std: Standard deviation
            min_cgpa: Minimum CGPA value (typically 0.0)
            max_cgpa: Maximum CGPA value (typically 8.0)
        """
        self.mean = mean
        self.std = std
        self.min_cgpa = min_cgpa
        self.max_cgpa = max_cgpa
    
    def gaussian_score(self, cgpa: float) -> float:
        """
        Calculate Gaussian-based score for a given CGPA
        
        Args:
            cgpa: Student's CGPA value
            
        Returns:
            Normalized score between 0 and 1
        """
        if cgpa < self.min_cgpa or cgpa > self.max_cgpa:
            return 0.0
        
        # Gaussian formula: (1/√(2πσ²)) * e^(-(x-μ)²/2σ²)
        exponent = -((cgpa - self.mean) ** 2) / (2 * self.std ** 2)
        gaussian = (1 / (self.std * sqrt(2 * pi))) * exp(exponent)
        
        # Normalize to [0, 1]
        max_gaussian = (1 / (self.std * sqrt(2 * pi)))
        return gaussian / max_gaussian
    
    def score_array(self, cgpas: np.ndarray) -> np.ndarray:
        """Score multiple CGPA values"""
        return np.array([self.gaussian_score(cgpa) for cgpa in cgpas])


class SkillsMatcher:
    """
    Jaccard Similarity for Skills Matching
    Measures compatibility between candidate's skills and job requirements
    """
    
    @staticmethod
    def jaccard_similarity(candidate_skills: Set[str], job_skills: Set[str]) -> float:
        """
        Calculate Jaccard similarity between two skill sets
        Jaccard = |A ∩ B| / |A ∪ B|
        
        Args:
            candidate_skills: Set of candidate's skills
            job_skills: Set of required job skills
            
        Returns:
            Similarity score between 0 and 1
        """
        if not candidate_skills and not job_skills:
            return 1.0
        
        if not job_skills:
            return 0.0
        
        intersection = len(candidate_skills & job_skills)
        union = len(candidate_skills | job_skills)
        
        if union == 0:
            return 0.0
        
        return intersection / union
    
    @staticmethod
    def skill_coverage_score(candidate_skills: Set[str], 
                            job_skills: Set[str]) -> float:
        """
        Calculate coverage score - what percentage of required skills candidate has
        
        Returns:
            Coverage score between 0 and 1
        """
        if not job_skills:
            return 1.0
        
        intersection = len(candidate_skills & job_skills)
        return intersection / len(job_skills)
    
    @staticmethod
    def weighted_skill_match(candidate_skills: Dict[str, float],
                            job_skills: Dict[str, float]) -> float:
        """
        Calculate weighted skill match considering skill proficiency levels
        
        Args:
            candidate_skills: {skill_name: proficiency_level (0-1)}
            job_skills: {skill_name: required_level (0-1)}
            
        Returns:
            Weighted similarity score
        """
        if not job_skills:
            return 1.0
        
        total_required_level = sum(job_skills.values())
        if total_required_level == 0:
            return 0.0
        
        matched_level = 0.0
        for skill, required_level in job_skills.items():
            if skill in candidate_skills:
                # Score is minimum of candidate and required level
                matched_level += min(candidate_skills[skill], required_level)
            # If skill not present, add 0
        
        return matched_level / total_required_level


class LocationMatcher:
    """
    Location Preference Matching
    """
    
    @staticmethod
    def location_match(candidate_location: str, job_locations: List[str]) -> float:
        """
        Check if candidate's preferred location matches job locations
        
        Returns:
            1.0 if match, 0.0 if no match
        """
        if not job_locations:
            return 1.0
        
        return 1.0 if candidate_location.lower() in [loc.lower() for loc in job_locations] else 0.0
    
    @staticmethod
    def location_flexibility_score(candidate_locations: List[str], 
                                  job_locations: List[str],
                                  remote_allowed: bool = True) -> float:
        """
        Score based on location flexibility
        
        Args:
            candidate_locations: List of acceptable locations for candidate
            job_locations: List of job locations
            remote_allowed: Whether remote work is acceptable
            
        Returns:
            Flexibility score between 0 and 1
        """
        if not job_locations:
            return 1.0
        
        candidate_locs = {loc.lower() for loc in candidate_locations}
        job_locs = {loc.lower() for loc in job_locations}
        
        # Check for direct matches
        matches = len(candidate_locs & job_locs)
        
        # If remote is acceptable, give partial credit
        if remote_allowed and 'remote' in job_locs:
            if matches > 0:
                return 1.0
            else:
                return 0.5
        
        if matches > 0:
            return 1.0
        return 0.0


class ExperienceScorer:
    """
    Experience-based Scoring
    """
    
    @staticmethod
    def years_of_experience_score(candidate_years: float, 
                                 min_required: float,
                                 max_preferred: float) -> float:
        """
        Score candidate based on years of experience
        
        Args:
            candidate_years: Years of relevant experience
            min_required: Minimum required years
            max_preferred: Maximum preferred years
            
        Returns:
            Score between 0 and 1
        """
        if candidate_years < min_required:
            return 0.0
        
        if candidate_years <= max_preferred:
            if max_preferred <= min_required:
                return 1.0
            # Linear increase from 0 at min_required to 1 at max_preferred
            return (candidate_years - min_required) / (max_preferred - min_required)
        
        # Overqualified - slight penalty
        excess = candidate_years - max_preferred
        return max(0.0, 1.0 - 0.05 * excess)
    
    @staticmethod
    def relevant_experience_score(candidate_roles: List[str],
                                 required_roles: List[str]) -> float:
        """
        Score based on relevant job roles/positions held
        
        Args:
            candidate_roles: List of previous job titles/roles
            required_roles: List of relevant job titles
            
        Returns:
            Score between 0 and 1
        """
        if not required_roles:
            return 1.0
        
        candidate_roles_lower = {role.lower() for role in candidate_roles}
        required_roles_lower = {role.lower() for role in required_roles}
        
        matches = len(candidate_roles_lower & required_roles_lower)
        return matches / len(required_roles_lower)


class DomainMatcher:
    """
    Domain/Industry Expertise Matching
    """
    
    @staticmethod
    def domain_similarity(candidate_domains: Set[str], 
                         job_domains: Set[str]) -> float:
        """
        Calculate similarity between candidate's domain expertise and job requirements
        
        Returns:
            Jaccard similarity score
        """
        if not candidate_domains and not job_domains:
            return 1.0
        
        if not job_domains:
            return 0.0
        
        intersection = len(candidate_domains & job_domains)
        union = len(candidate_domains | job_domains)
        
        return intersection / union if union > 0 else 0.0
    
    @staticmethod
    def domain_relevance_score(candidate_domains: Dict[str, float],
                              job_domains: Set[str]) -> float:
        """
        Score based on candidate's expertise in required domains
        
        Args:
            candidate_domains: {domain: expertise_level (0-1)}
            job_domains: Set of required domains
            
        Returns:
            Relevance score
        """
        if not job_domains:
            return 1.0
        
        total_expertise = sum(
            candidate_domains.get(domain, 0.0) 
            for domain in job_domains
        )
        
        return total_expertise / len(job_domains)


class FeatureExtractor:
    """
    Extracts and normalizes features for recommendation model
    """
    
    def __init__(self):
        self.cgpa_scorer = CGPAScoring()
        self.skills_matcher = SkillsMatcher()
        self.location_matcher = LocationMatcher()
        self.experience_scorer = ExperienceScorer()
        self.domain_matcher = DomainMatcher()
    
    def extract_features(self,
                        candidate: Dict,
                        job: Dict) -> np.ndarray:
        """
        Extract and normalize features for a candidate-job pair
        
        Args:
            candidate: Dictionary with candidate details
            job: Dictionary with job details
            
        Returns:
            Feature vector as numpy array
        """
        features = []
        
        # 1. Skills Match (Jaccard Similarity)
        candidate_skills = self._normalized_set(candidate.get('skills', []))
        job_skills = self._normalized_set(job.get('required_skills', []))
        skills_match = self.skills_matcher.jaccard_similarity(candidate_skills, job_skills)
        features.append(skills_match)
        
        # 2. CGPA Score (Gaussian-based)
        cgpa = candidate.get('cgpa', 5.0)
        min_cgpa = job.get('min_cgpa', 4.0)
        max_cgpa = job.get('max_cgpa', 8.0)
        
        # Create job-specific CGPA scorer
        job_cgpa_scorer = CGPAScoring(mean=(min_cgpa + max_cgpa) / 2)
        cgpa_score = job_cgpa_scorer.gaussian_score(cgpa)
        features.append(cgpa_score)
        
        # 3. Years of Experience
        years = candidate.get('years_of_experience', 0)
        min_exp = job.get('min_experience', 0)
        max_exp = job.get('max_experience', 10)
        exp_score = self.experience_scorer.years_of_experience_score(years, min_exp, max_exp)
        features.append(exp_score)
        
        # 4. Domain Match
        candidate_domains = self._normalized_set(candidate.get('domains', []))
        job_domains = self._normalized_set(job.get('domains', []))
        domain_score = self.domain_matcher.domain_similarity(candidate_domains, job_domains)
        features.append(domain_score)
        
        # 5. Location Preference
        candidate_location = candidate.get('preferred_location', '')
        job_locations = job.get('locations', [])
        location_score = self.location_matcher.location_match(candidate_location, job_locations)
        features.append(location_score)
        
        return np.array(features)

    @staticmethod
    def _normalized_set(values: List[str]) -> Set[str]:
        """Normalize list values before set-based similarity calculations."""
        return {str(value).strip().lower() for value in values if str(value).strip()}
    
    def extract_batch_features(self,
                              candidates: List[Dict],
                              jobs: List[Dict]) -> np.ndarray:
        """
        Extract features for all candidate-job pairs
        
        Returns:
            Feature matrix of shape (n_candidates, n_jobs, n_features)
        """
        n_candidates = len(candidates)
        n_jobs = len(jobs)
        n_features = 5
        
        feature_matrix = np.zeros((n_candidates, n_jobs, n_features))
        
        for i, candidate in enumerate(candidates):
            for j, job in enumerate(jobs):
                feature_matrix[i, j] = self.extract_features(candidate, job)
        
        return feature_matrix
