document.addEventListener('DOMContentLoaded', () => {
    loadCandidates();

    document.getElementById('manualCandidateForm').addEventListener('submit', saveCandidateProfile);
    document.getElementById('resumeCandidateForm').addEventListener('submit', saveCandidateProfile);
});

function switchProfileMode(mode) {
    document.querySelectorAll('.entry-mode-button').forEach((button) => {
        button.classList.toggle('active', button.dataset.mode === mode);
    });
    document.querySelectorAll('.profile-entry-form').forEach((form) => {
        form.classList.toggle('active', form.id === `${mode}CandidateForm`);
    });
}
function toggleScoreInput(prefix) {

    const scoreType =
        document.getElementById(
            `${prefix}ScoreType`
        ).value;

    const cgpa8Group =
        document.getElementById(
            `${prefix}Cgpa8Group`
        );

    const cgpa4Group =
        document.getElementById(
            `${prefix}Cgpa4Group`
        );

    const percentageGroup =
        document.getElementById(
            `${prefix}PercentageGroup`
        );

    cgpa8Group.style.display = 'none';
    cgpa4Group.style.display = 'none';
    percentageGroup.style.display = 'none';

    document.getElementById(
        `${prefix}Cgpa8`
    ).required = false;

    document.getElementById(
        `${prefix}Cgpa4`
    ).required = false;

    document.getElementById(
        `${prefix}Percentage`
    ).required = false;

    if (scoreType === 'cgpa8') {

        cgpa8Group.style.display = 'block';

        document.getElementById(
            `${prefix}Cgpa8`
        ).required = true;

    } else if (scoreType === 'cgpa4') {

        cgpa4Group.style.display = 'block';

        document.getElementById(
            `${prefix}Cgpa4`
        ).required = true;

    } else {

        percentageGroup.style.display = 'block';

        document.getElementById(
            `${prefix}Percentage`
        ).required = true;
    }
}

async function saveCandidateProfile(event) {

    event.preventDefault();

    const form = event.target;

    const payload =
        new FormData(form);

    const scoreType =
        payload.get('score_type');

    if (scoreType === 'cgpa4') {

        const cgpa4 =
            parseFloat(
                payload.get('cgpa4') || 0
            );

        payload.set(
            'cgpa',
            (cgpa4 * 2).toFixed(2)
        );

    } else if (scoreType === 'cgpa8') {

        payload.set(
            'cgpa',
            payload.get('cgpa8')
        );
    }

    try {

        const response =
            await fetch('/api/candidates', {
                method: 'POST',
                body: payload
            });

        const result =
            await response.json();

        if (!response.ok) {

            throw new Error(
                result.error ||
                'Unable to save profile'
            );
        }

        form.reset();

        showMessage(
            'success',
            'Profile saved successfully.'
        );

        loadCandidates();

    } catch (error) {

        showMessage(
            'error',
            error.message
        );
    }
}

async function loadCandidates() {
    const container = document.getElementById('candidatesContainer');
    container.innerHTML = '<p class="loading">Loading candidates...</p>';
    try {
        const response = await fetch('/api/candidates');
        const result = await response.json();
        if (!response.ok) throw new Error(result.error || 'Unable to load candidates');

        if (!result.data.length) {
            container.innerHTML = '<p class="muted">No profiles yet. Add the first student profile on the left.</p>';
            return;
        }

        container.innerHTML = result.data.map((candidate) => `
            <article class="candidate-card data-card">
                <h4>${candidate.name}</h4>
                <p class="muted">${candidate.email}</p>
                <p><strong>Score:</strong> ${academicScoreLabel(candidate)} · <strong>Experience:</strong> ${candidate.years_of_experience} years</p>
                <div class="tags">${tagList(candidate.skills)}</div>
                ${candidate.resume_url ? `
                    <p class="small-text">
                        <i class="fas fa-file-lines"></i>
                        <a href="${candidate.resume_url}">${candidate.resume_original_name || 'Download resume'}</a>
                    </p>
                ` : '<p class="small-text">No resume uploaded</p>'}
                <div class="actions" style="margin-top: 12px;">
                    <a class="btn btn-primary" href="/recommendations?candidate=${candidate.id}">
                        <i class="fas fa-chart-line"></i> Rank Jobs
                    </a>
                    <button class="btn btn-danger" onclick="deleteCandidate(${candidate.id})">
                        <i class="fas fa-trash"></i> Delete
                    </button>
                </div>
            </article>
        `).join('');
    } catch (error) {
        container.innerHTML = `<p class="muted">${error.message}</p>`;
    }
}

function academicScoreLabel(candidate) {
    if (candidate.score_type === 'percentage' && candidate.percentage !== null && candidate.percentage !== undefined) {
        return `${candidate.percentage}% (${candidate.cgpa}/8 CGPA equivalent)`;
    }
    return `${candidate.cgpa}/8 CGPA`;
}

async function deleteCandidate(candidateId) {
    try {
        const response = await fetch(`/api/candidates/${candidateId}`, { method: 'DELETE' });
        const result = await response.json();
        if (!response.ok) throw new Error(result.error || 'Unable to delete candidate');
        showMessage('success', 'Candidate deleted.');
        loadCandidates();
    } catch (error) {
        showMessage('error', error.message);
    }
}
