const API = '/api';
function getToken() { return localStorage.getItem('token'); }

async function apiFetch(url, options = {}) {
    const headers = { 'Content-Type': 'application/json', ...(options.headers || {}) };
    const token = getToken();
    if (token) headers['Authorization'] = `Token ${token}`;
    const res = await fetch(url, { ...options, headers });
    if (!res.ok) throw new Error(`Error ${res.status}`);
    return res.json();
}

async function login(username, password) {
    const res = await fetch(`${API}/auth/token/`, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ username, password })
    });
    const data = await res.json();
    if (data.token) localStorage.setItem('token', data.token);
    return data.token;
}