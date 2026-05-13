function showMessage(type, message) {
    const box = document.getElementById(type === 'error' ? 'errorMessage' : 'successMessage');
    const text = document.getElementById(type === 'error' ? 'errorText' : 'successText');
    if (!box || !text) return;
    text.textContent = message;
    box.style.display = 'block';
    setTimeout(() => {
        box.style.display = 'none';
    }, 3600);
}

function splitValues(value) {
    return value
        .split(',')
        .map((item) => item.trim())
        .filter(Boolean);
}

function formatPercent(value) {
    return `${Math.round((Number(value) || 0) * 100)}%`;
}

function tagList(values) {
    if (!values || values.length === 0) return '<span class="muted">Not specified</span>';
    return values.map((value) => `<span class="tag">${value}</span>`).join('');
}
