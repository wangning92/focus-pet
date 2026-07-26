(function () {
    const TOKEN_KEY = 'focusPetToken';

    async function request(path, options = {}) {
        const headers = { ...(options.headers || {}) };
        if (options.body && !(options.body instanceof FormData)) {
            headers['Content-Type'] = 'application/json';
        }
        const token = localStorage.getItem(TOKEN_KEY);
        if (token) headers.Authorization = `Bearer ${token}`;
        let response;
        try {
            response = await fetch(`/api${path}`, { ...options, headers });
        } catch (_) {
            throw new Error('无法连接后端，请确认通过 http://127.0.0.1:5000 访问');
        }
        const payload = await response.json().catch(() => ({}));
        if (response.status === 401) {
            localStorage.removeItem(TOKEN_KEY);
            if (!location.pathname.endsWith('/login.html')) {
                location.href = `/login.html?next=${encodeURIComponent(location.pathname + location.search)}`;
            }
        }
        if (!response.ok || payload.code !== 200) {
            throw new Error(payload.message || `请求失败 (${response.status})`);
        }
        return payload.data;
    }

    function json(method, body) {
        return { method, body: JSON.stringify(body || {}) };
    }

    window.FocusPetAPI = {
        hasToken: () => Boolean(localStorage.getItem(TOKEN_KEY)),
        setToken: token => localStorage.setItem(TOKEN_KEY, token),
        logout() {
            localStorage.removeItem(TOKEN_KEY);
            location.href = '/login.html';
        },
        request,
        login: (username, password) => request('/auth/login', json('POST', { username, password })),
        register: data => request('/auth/register', json('POST', data)),
        profile: () => request('/auth/profile'),
        updateProfile: data => request('/auth/profile', json('PUT', data)),
        tasks: () => request('/tasks'),
        createTask: data => request('/tasks', json('POST', data)),
        deleteTask: id => request(`/tasks/${id}`, { method: 'DELETE' }),
        startFocus: data => request('/focus/start', json('POST', data)),
        pauseFocus: session_id => request('/focus/pause', json('PUT', { session_id })),
        resetFocus: session_id => request('/focus/reset', json('PUT', { session_id })),
        completeFocus: session_id => request('/focus/complete', json('POST', { session_id })),
        records: () => request('/focus/records'),
        pet: () => request('/pet/status'),
        carePet: action => request(`/pet/${action}`, { method: 'POST' }),
        summary: () => request('/stats/summary'),
        pie: () => request('/stats/pie'),
        line: () => request('/stats/line')
    };
})();
