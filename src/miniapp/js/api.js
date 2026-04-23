/**
 * Shared API client with Telegram initData header injection.
 */
const API = {
    baseUrl: '',

    getInitData() {
        return Telegram.WebApp.initData || '';
    },

    async request(path, options = {}) {
        const url = this.baseUrl + path;
        const headers = {
            'Content-Type': 'application/json',
            'X-Telegram-Init-Data': this.getInitData(),
            ...(options.headers || {}),
        };

        try {
            const resp = await fetch(url, { ...options, headers });
            if (!resp.ok) {
                const err = await resp.json().catch(() => ({ detail: resp.statusText }));
                throw new Error(err.detail || 'Request failed');
            }
            return await resp.json();
        } catch (e) {
            showError(e.message);
            throw e;
        }
    },

    get(path) {
        return this.request(path);
    },

    post(path, body) {
        return this.request(path, {
            method: 'POST',
            body: JSON.stringify(body),
        });
    },
};

function showError(msg) {
    const el = document.getElementById('error');
    el.textContent = msg;
    el.style.display = 'block';
    setTimeout(() => { el.style.display = 'none'; }, 5000);
}

function hideLoading() {
    document.getElementById('loading').style.display = 'none';
}

function showLoading() {
    document.getElementById('loading').style.display = 'block';
}
