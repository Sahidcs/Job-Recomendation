// static/js/recommendations.js

document.addEventListener('DOMContentLoaded', () => {
    loadCandidates();

    const urlParams = new URLSearchParams(window.location.search);
    const candidateId = urlParams.get('candidate');

    if (candidateId) {
        setTimeout(() => {
            document.getElementById('candidateSelect').value = candidateId;
            generateRecommendations();
        }, 500);
    }
});

// ==========================
// LOAD CANDIDATES
// ==========================
async function loadCandidates() {
    try {
        const response = await fetch('/api/candidates');
        const result = await response.json();

        console.log('Candidates:', result);

        const candidates = result.data || result;

        const select = document.getElementById('candidateSelect');

        select.innerHTML = `
            <option value="">-- Choose a candidate --</option>
        `;

        candidates.forEach(candidate => {
            select.innerHTML += `
                <option value="${candidate.id}">
                    ${candidate.name} (${candidate.email})
                </option>
            `;
        });

    } catch (error) {
        console.error('Error loading candidates:', error);
        showError('Failed to load candidates');
    }
}

// ==========================
// GENERATE RECOMMENDATIONS
// ==========================
async function generateRecommendations() {

    const candidateId = document.getElementById('candidateSelect').value;

    if (!candidateId) {
        showError('Please select a candidate');
        return;
    }

    try {

        document.getElementById('emptyState').style.display = 'none';

        const response = await fetch(`/api/recommendations/${candidateId}`);
        const result = await response.json();

        console.log('Recommendations:', result);

        const recommendations =
            result.data ||
            result.recommendations ||
            result;

        const jobs =
            recommendations.recommendations ||
            recommendations.jobs ||
            recommendations;

        console.log('Jobs Array:', jobs);

        if (!Array.isArray(jobs) || jobs.length === 0) {

            document.getElementById('recommendationsContainer').style.display = 'block';

            document.getElementById('jobsList').innerHTML = `
                <div class="empty-jobs">
                    <i class="fas fa-briefcase"></i>
                    <h3>No Recommendations Found</h3>
                    <p>No matching jobs available right now.</p>
                </div>
            `;

            return;
        }

        loadCandidateInfo(candidateId);

        renderJobs(jobs);

        document.getElementById('recommendationsContainer').style.display = 'block';

    } catch (error) {
        console.error(error);
        showError('Failed to generate recommendations');
    }
}

// ==========================
// LOAD CANDIDATE INFO
// ==========================
async function loadCandidateInfo(candidateId) {

    try {

        const response = await fetch('/api/candidates');
        const result = await response.json();

        const candidates = result.data || result;

        const candidate = candidates.find(
            c => String(c.id) === String(candidateId)
        );

        if (!candidate) return;

        document.getElementById('candidateInfo').style.display = 'block';

        document.getElementById('candidateName').textContent =
            candidate.name || 'Unknown';

        document.getElementById('candidateEmail').textContent =
            candidate.email || 'N/A';

        document.getElementById('candidateCGPA').textContent =
            candidate.cgpa || 'N/A';

        document.getElementById('candidateExperience').textContent =
            `${candidate.years_of_experience || 0} years`;

        document.getElementById('candidateLocation').textContent =
            candidate.preferred_location || 'Remote';

        document.getElementById('candidateResume').textContent =
            candidate.bio || '';

        const skillsContainer =
            document.getElementById('candidateSkillsTags');

        skillsContainer.innerHTML = '';

        (candidate.skills || []).forEach(skill => {

            skillsContainer.innerHTML += `
                <span class="tag">${skill}</span>
            `;
        });

    } catch (error) {
        console.error(error);
    }
}

// ==========================
// RENDER JOBS
// ==========================
function renderJobs(jobs) {

    const jobsList = document.getElementById('jobsList');

    jobsList.innerHTML = '';

    jobs.forEach(item => {

        console.log('Job Object:', item);

        const job = item.job || item;

        const title =
            job.title ||
            'Untitled Job';

        const company =
            job.company ||
            'Unknown Company';

        const description =
            job.description ||
            'No description available';

        const location =
            (job.locations && job.locations.join(', ')) ||
            job.location ||
            'Remote';

        const jobType =
            job.job_type ||
            'Full-time';

        const datePosted =
            formatDate(job.date_posted);

        const score =
            Math.round((item.score || 0) * 100);

        const applyUrl =
            job.source_url ||
            job.apply_url ||
            '#';

        const skills =
            job.required_skills || [];

        jobsList.innerHTML += `

        <div class="job-card">

            <div class="job-header">

                <div class="job-title-section">

                    <h2 class="job-title">
                        ${title}
                    </h2>

                    <h3 class="company-name">
                        <i class="fas fa-building"></i>
                        <strong>${company}</strong>
                    </h3>

                    <div class="match-score">
                        ${score}% Match
                    </div>

                </div>

            </div>

            <div class="job-meta">

                <span>
                    <i class="fas fa-location-dot"></i>
                    ${location}
                </span>

                <span>
                    <i class="fas fa-briefcase"></i>
                    ${jobType}
                </span>

                <span>
                    <i class="fas fa-calendar"></i>
                    ${datePosted}
                </span>

            </div>

            <div class="job-description">

                ${description}

            </div>

            ${
                skills.length
                ? `
                    <div class="job-skills">
                        ${skills.map(skill => `
                            <span class="skill-tag">${skill}</span>
                        `).join('')}
                    </div>
                `
                : ''
            }

            <div class="job-footer">

                <a
                    href="${applyUrl}"
                    target="_blank"
                    rel="noopener noreferrer"
                    class="btn btn-primary apply-btn"
                >
                    <i class="fas fa-paper-plane"></i>
                    Apply Now
                </a>

            </div>

        </div>

        `;
    });
}

// ==========================
// FORMAT DATE
// ==========================
function formatDate(dateString) {

    if (!dateString) return 'N/A';

    try {

        const date = new Date(dateString);

        return date.toLocaleDateString('en-IN', {
            day: 'numeric',
            month: 'short',
            year: 'numeric'
        });

    } catch {

        return dateString;
    }
}

// ==========================
// ERROR MESSAGE
// ==========================
function showError(message) {

    const errorBox =
        document.getElementById('errorMessage');

    const errorText =
        document.getElementById('errorText');

    errorText.textContent = message;

    errorBox.style.display = 'block';

    setTimeout(() => {
        errorBox.style.display = 'none';
    }, 4000);
}