const API_URL = window.location.origin.includes('localhost')
    ? 'http://localhost:8000'
    : ''; // In production, same origin or configured endpoint

async function apiGet(path, params = {}) {
    const url = new URL(`${API_URL}${path}`);
    Object.entries(params).forEach(([key, value]) => {
        if (value !== null && value !== undefined && value !== '') {
            url.searchParams.append(key, value);
        }
    });
    const response = await fetch(url);
    return response.json();
}

async function apiPost(path, body) {
    const response = await fetch(`${API_URL}${path}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
    });
    return { ok: response.ok, status: response.status, data: await response.json() };
}

async function apiPatch(path, body) {
    const response = await fetch(`${API_URL}${path}`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
    });
    return { ok: response.ok, status: response.status, data: await response.json() };
}
