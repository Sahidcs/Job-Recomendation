"""
External job importers.

The app imports internet job openings into the local jobs table first. The
recommendation engine then ranks those server-side records, which keeps ranking
stable and lets us deduplicate listings from multiple providers.
"""

from datetime import datetime
import os
import re
from html import unescape

import requests


DEFAULT_SKILLS = [
    'python', 'java', 'javascript', 'typescript', 'react', 'node', 'django',
    'flask', 'sql', 'postgresql', 'mysql', 'mongodb', 'aws', 'azure', 'docker',
    'kubernetes', 'machine learning', 'tensorflow', 'pandas', 'excel', 'data',
    'analytics', 'html', 'css', 'spring boot', 'devops', 'git'
]


class ExternalJobImporter:
    """Fetch and normalize jobs from public APIs and optional paid APIs."""

    def __init__(self, timeout=12):
        self.timeout = timeout

    def fetch_jobs(self, query='', location='', limit=40, providers=None):
        providers = providers or ['remotive', 'arbeitnow', 'theirstack']
        jobs = []
        errors = []

        for provider in providers:
            try:
                if provider == 'remotive':
                    jobs.extend(self._fetch_remotive(query, limit))
                elif provider == 'arbeitnow':
                    jobs.extend(self._fetch_arbeitnow(query, location, limit))
                elif provider == 'theirstack':
                    jobs.extend(self._fetch_theirstack(query, location, limit))
            except Exception as exc:
                errors.append(f'{provider}: {exc}')

        return self._deduplicate(jobs)[:limit], errors

    def _fetch_remotive(self, query, limit):
        params = {'limit': min(limit, 50)}
        if query:
            params['search'] = query

        response = requests.get(
            'https://remotive.com/api/remote-jobs',
            params=params,
            timeout=self.timeout,
            headers={'User-Agent': 'JobMatchAI/1.0'}
        )
        response.raise_for_status()
        payload = response.json()

        normalized = []
        for item in payload.get('jobs', [])[:limit]:
            tags = item.get('tags') or []
            description = self._clean_html(item.get('description', ''))
            normalized.append({
                'title': item.get('title') or 'Untitled role',
                'company': item.get('company_name') or 'Unknown company',
                'description': description[:2500],
                'required_skills': self._infer_skills(description, tags),
                'domains': [item.get('category')] if item.get('category') else [],
                'locations': [item.get('candidate_required_location') or 'Remote'],
                'min_experience': 0,
                'max_experience': 10,
                'min_cgpa': 4.0,
                'max_cgpa': 8.0,
                'salary_min': None,
                'salary_max': None,
                'job_type': item.get('job_type') or 'Full-time',
                'source': 'Remotive',
                'source_url': item.get('url'),
                'external_id': str(item.get('id') or item.get('url') or ''),
                'date_posted': item.get('publication_date')
            })
        return normalized

    def _fetch_arbeitnow(self, query, location, limit):
        response = requests.get(
            'https://www.arbeitnow.com/api/job-board-api',
            timeout=self.timeout,
            headers={'User-Agent': 'JobMatchAI/1.0'}
        )
        response.raise_for_status()
        payload = response.json()
        items = payload.get('data', payload if isinstance(payload, list) else [])

        query_terms = self._terms(query)
        location_terms = self._terms(location)
        normalized = []
        for item in items:
            haystack = ' '.join([
                str(item.get('title', '')),
                str(item.get('company_name', '')),
                str(item.get('description', '')),
                ' '.join(item.get('tags') or []),
                str(item.get('location', ''))
            ]).lower()
            if query_terms and not any(term in haystack for term in query_terms):
                continue
            if location_terms and not any(term in haystack for term in location_terms):
                continue

            tags = item.get('tags') or []
            description = self._clean_html(item.get('description', ''))
            normalized.append({
                'title': item.get('title') or 'Untitled role',
                'company': item.get('company_name') or 'Unknown company',
                'description': description[:2500],
                'required_skills': self._infer_skills(description, tags),
                'domains': tags[:3],
                'locations': [item.get('location') or ('Remote' if item.get('remote') else 'Not specified')],
                'min_experience': 0,
                'max_experience': 10,
                'min_cgpa': 4.0,
                'max_cgpa': 8.0,
                'salary_min': None,
                'salary_max': None,
                'job_type': 'Full-time',
                'source': 'Arbeitnow',
                'source_url': item.get('url'),
                'external_id': str(item.get('slug') or item.get('url') or ''),
                'date_posted': self._format_timestamp(item.get('created_at'))
            })
            if len(normalized) >= limit:
                break
        return normalized

    def _fetch_theirstack(self, query, location, limit):
        token = os.environ.get('THEIRSTACK_API_KEY')
        if not token:
            return []

        payload = {
            'posted_at_max_age_days': 30,
            'limit': min(limit, 25),
            'job_title_or': [query] if query else None,
            'job_location_pattern_or': [location] if location else None
        }
        payload = {key: value for key, value in payload.items() if value}

        response = requests.post(
            'https://api.theirstack.com/v1/jobs/search',
            json=payload,
            timeout=self.timeout,
            headers={
                'Authorization': f'Bearer {token}',
                'Content-Type': 'application/json',
                'User-Agent': 'JobMatchAI/1.0'
            }
        )
        response.raise_for_status()
        data = response.json().get('data', [])

        normalized = []
        for item in data:
            description = self._clean_html(item.get('description', ''))
            normalized.append({
                'title': item.get('job_title') or item.get('title') or 'Untitled role',
                'company': item.get('company') or item.get('company_name') or 'Unknown company',
                'description': description[:2500],
                'required_skills': self._infer_skills(description, item.get('technologies') or []),
                'domains': item.get('industry') if isinstance(item.get('industry'), list) else [],
                'locations': [item.get('location') or 'Not specified'],
                'min_experience': 0,
                'max_experience': 10,
                'min_cgpa': 4.0,
                'max_cgpa': 8.0,
                'salary_min': None,
                'salary_max': None,
                'job_type': item.get('employment_type') or 'Full-time',
                'source': 'TheirStack',
                'source_url': item.get('url') or item.get('final_url'),
                'external_id': str(item.get('id') or item.get('url') or ''),
                'date_posted': item.get('date_posted')
            })
        return normalized

    def _deduplicate(self, jobs):
        seen = set()
        unique = []
        for job in jobs:
            key = (
                (job.get('source_url') or '').strip().lower()
                or f"{job.get('title', '').lower()}|{job.get('company', '').lower()}"
            )
            if key in seen:
                continue
            seen.add(key)
            unique.append(job)
        return unique

    @staticmethod
    def _terms(value):
        return [term.strip().lower() for term in re.split(r'[, ]+', value or '') if len(term.strip()) > 2]

    @staticmethod
    def _clean_html(value):
        text = re.sub(r'<[^>]+>', ' ', value or '')
        return re.sub(r'\s+', ' ', unescape(text)).strip()

    @staticmethod
    def _infer_skills(description, tags):
        found = {str(tag).strip() for tag in tags if str(tag).strip()}
        lower_description = (description or '').lower()
        for skill in DEFAULT_SKILLS:
            if skill in lower_description:
                found.add(skill.title())
        return sorted(found)[:12]

    @staticmethod
    def _format_timestamp(value):
        if not value:
            return None
        try:
            return datetime.fromtimestamp(int(value)).date().isoformat()
        except (TypeError, ValueError, OSError):
            return str(value)
