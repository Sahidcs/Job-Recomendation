document.addEventListener('DOMContentLoaded', () => {
    loadStats();
    loadJobs();
    loadCandidates();
    loadMetrics();

    document.getElementById('internetJobsForm').addEventListener('submit', importInternetJobs);
    document.getElementById('jobForm').addEventListener('submit', createManualJob);
});

async function createManualJob(event) {
    event.preventDefault();
    const form = event.target;
    const payload = {
        title: form.title.value.trim(),
        company: form.company.value.trim(),
        description: form.description.value.trim(),
        required_skills: splitValues(form.required_skills.value),
        domains: splitValues(form.domains.value),
        locations: splitValues(form.locations.value),
        job_type: form.job_type.value,
        min_experience: Number(form.min_experience.value || 0),
        max_experience: Number(form.max_experience.value || 10),
        min_cgpa: Number(form.min_cgpa.value || 4),
        max_cgpa: Number(form.max_cgpa.value || 8),
        is_active: true
    };

    try {
        const response = await fetch('/api/jobs', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        const result = await response.json();
        if (!response.ok) throw new Error(result.error || 'Unable to create job');
        form.reset();
        document.getElementById('maxExp').value = 10;
        document.getElementById('minCGPA').value = 4.0;
        document.getElementById('maxCGPA').value = 8.0;
        showMessage('success', 'Job posting created.');
        loadStats();
        loadJobs();
    } catch (error) {
        showMessage('error', error.message);
    }
}

function switchTab(tabName) {
    document.querySelectorAll('.admin-tab').forEach((tab) => tab.classList.remove('active'));
    document.querySelectorAll('.tab-button').forEach((button) => button.classList.remove('active'));
    document.getElementById(`${tabName}Tab`).classList.add('active');
    document.querySelector(`[onclick="switchTab('${tabName}')"]`).classList.add('active');
}

async function loadStats() {
    try {
        const response = await fetch('/api/stats');
        const result = await response.json();
        if (!response.ok) throw new Error(result.error || 'Unable to load stats');
        document.getElementById('totalCandidates').textContent = result.data.total_candidates;
        document.getElementById('totalJobs').textContent = result.data.total_jobs;
        document.getElementById('activeJobs').textContent = result.data.active_jobs;
        document.getElementById('totalRecommendations').textContent = result.data.total_recommendations;
    } catch (error) {
        showMessage('error', error.message);
    }
}

async function loadJobs() {
    const list = document.getElementById('jobsList');
    list.innerHTML = '<p class="loading">Loading jobs...</p>';
    try {
        const response = await fetch('/api/jobs');
        const result = await response.json();
        if (!response.ok) throw new Error(result.error || 'Unable to load jobs');
        list.innerHTML = result.data.length
            ? result.data.map(jobCard).join('')
            : '<p class="muted">No jobs yet. Create one above, sync internet jobs, or load sample data.</p>';
    } catch (error) {
        list.innerHTML = `<p class="muted">${error.message}</p>`;
    }
}

function jobCard(job) {
    return `
        <article class="data-card">
            <h4>${job.title}</h4>
            <p class="muted">${job.company} - ${job.job_type || 'Full-time'} - ${(job.locations || []).join(', ') || 'Location flexible'}</p>
            <p>${job.description || 'No description provided.'}</p>
            <div class="tags">${tagList(job.required_skills)}</div>
            <p class="small-text">CGPA ${job.min_cgpa}-${job.max_cgpa} / 8 - Experience ${job.min_experience}-${job.max_experience} years</p>
            <p class="small-text">
                Source: ${job.source || 'manual'}
                ${job.source_url ? ` - <a href="${job.source_url}" target="_blank" rel="noopener">Open listing</a>` : ''}
                ${job.date_posted ? ` - Posted ${job.date_posted}` : ''}
            </p>
            <button class="btn btn-danger" onclick="deleteJob(${job.id})">
                <i class="fas fa-trash"></i> Delete
            </button>
        </article>
    `;
}

async function importInternetJobs(event) {
    event.preventDefault();
    const form = event.target;
    const status = document.getElementById('internetImportStatus');
    status.textContent = 'Fetching current job openings from internet providers...';

    const payload = {
        query: form.query.value.trim(),
        location: form.location.value.trim(),
        limit: Number(form.limit.value || 40),
        providers: form.providers.value.split(',').map((item) => item.trim()).filter(Boolean)
    };

    try {
        const response = await fetch('/api/jobs/import-current-openings', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        const result = await response.json();
        if (!response.ok) throw new Error(result.error || 'Unable to import internet jobs');
        status.textContent = `Fetched ${result.fetched}, imported ${result.imported}, updated ${result.updated}. Active jobs on server: ${result.active_jobs}.`;
        if (result.errors && result.errors.length) {
            status.textContent += ` Some providers reported: ${result.errors.join('; ')}`;
        }
        showMessage('success', 'Internet job openings synced.');
        loadStats();
        loadJobs();
    } catch (error) {
        status.textContent = error.message;
        showMessage('error', error.message);
    }
}

async function loadCandidates() {
    const list = document.getElementById('candidatesList');
    list.innerHTML = '<p class="loading">Loading candidates...</p>';
    try {
        const response = await fetch('/api/candidates');
        const result = await response.json();
        if (!response.ok) throw new Error(result.error || 'Unable to load candidates');
        list.innerHTML = result.data.length ? result.data.map((candidate) => `
            <article class="data-card">
                <h4>${candidate.name}</h4>
                <p class="muted">${candidate.email} - ${candidate.preferred_location || 'Any location'}</p>
                <p>${academicScoreLabel(candidate)} - Experience ${candidate.years_of_experience} years</p>
                <div class="tags">${tagList(candidate.skills)}</div>
                ${candidate.resume_url ? `<p class="small-text"><a href="${candidate.resume_url}"><i class="fas fa-file-lines"></i> ${candidate.resume_original_name || 'Download resume'}</a></p>` : ''}
            </article>
        `).join('') : '<p class="muted">No candidates yet.</p>';
    } catch (error) {
        list.innerHTML = `<p class="muted">${error.message}</p>`;
    }
}

function academicScoreLabel(candidate) {
    if (candidate.score_type === 'percentage' && candidate.percentage !== null && candidate.percentage !== undefined) {
        return `${candidate.percentage}% (${candidate.cgpa}/8 CGPA equivalent)`;
    }
    return `${candidate.cgpa}/8 CGPA`;
}

async function deleteJob(jobId) {
    try {
        const response = await fetch(`/api/jobs/${jobId}`, { method: 'DELETE' });
        const result = await response.json();
        if (!response.ok) throw new Error(result.error || 'Unable to delete job');
        showMessage('success', 'Job deleted.');
        loadStats();
        loadJobs();
    } catch (error) {
        showMessage('error', error.message);
    }
}

async function seedSampleData() {
    try {
        const response = await fetch('/api/seed-sample-data', { method: 'POST' });
        const result = await response.json();
        if (!response.ok) throw new Error(result.error || 'Unable to load sample data');
        showMessage('success', `Loaded ${result.candidates_created} candidates and ${result.jobs_created} jobs.`);
        loadStats();
        loadJobs();
        loadCandidates();
        loadMetrics();
    } catch (error) {
        showMessage('error', error.message);
    }
}

async function trainAndEvaluate() {
    try {
        const response = await fetch('/api/train-model', { method: 'POST' });
        const result = await response.json();
        if (!response.ok) throw new Error(result.error || 'Unable to evaluate models');
        showMessage('success', `Evaluated ${result.pairs_evaluated} candidate-job pairs.`);
        renderMetrics(result.evaluation);
        loadStats();
    } catch (error) {
        showMessage('error', error.message);
    }
}

async function loadMetrics() {
    try {
        const response = await fetch('/api/model-metrics');
        const result = await response.json();
        if (!response.ok) throw new Error(result.error || 'Unable to load metrics');
        const evaluation = {};
        result.data.forEach((item) => {
            evaluation[item.model_name] = { mse: item.mse, ndcg: item.ndcg };
        });
        renderMetrics(evaluation);
    } catch {
        renderMetrics({});
    }
}

function renderMetrics(evaluation) {
    const list = document.getElementById('metricsList');
    if (!list) return;
    const entries = Object.entries(evaluation || {});
    if (!entries.length) {
        list.innerHTML = '<p class="muted">Run evaluation after adding sample data or real profiles.</p>';
        return;
    }
    list.innerHTML = entries.map(([model, metrics]) => `
        <div class="metric-card">
            <span>${model}</span>
            <strong>MSE ${Number(metrics.mse || 0).toFixed(4)}</strong>
            <p class="muted">NDCG ${Number(metrics.ndcg || 0).toFixed(4)}</p>
        </div>
    `).join('');
}
