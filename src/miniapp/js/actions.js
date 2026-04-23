/**
 * Actions screen — context-aware inn actions.
 */
async function loadActions() {
    showLoading();
    try {
        const menuData = await API.get('/api/shop/menu');
        renderActions(menuData.menu || []);
    } catch (e) {
        renderActionsBasic();
    }
    hideLoading();
}

function renderActions(menu) {
    const el = document.getElementById('screen-actions');

    const food = menu.filter(m => m.type === 'food');
    const drinks = menu.filter(m => m.type === 'drink');
    const services = menu.filter(m => m.type === 'service');

    el.innerHTML = `
        <div class="card">
            <div class="card-title">Food</div>
            ${food.map(m => `
                <div class="item-row">
                    <div class="item-info">
                        <div class="item-name">${m.name}</div>
                        <div class="item-desc">${m.description}</div>
                        <div class="item-desc">${m.effect || ''}</div>
                    </div>
                    <div style="text-align:right">
                        <div class="item-qty">${m.price}g</div>
                        <button class="btn btn-sm" onclick="buyItem('${m.name}')">Buy</button>
                    </div>
                </div>
            `).join('')}
        </div>

        <div class="card">
            <div class="card-title">Drinks</div>
            ${drinks.map(m => `
                <div class="item-row">
                    <div class="item-info">
                        <div class="item-name">${m.name}</div>
                        <div class="item-desc">${m.description}</div>
                        <div class="item-desc">${m.effect || ''}</div>
                    </div>
                    <div style="text-align:right">
                        <div class="item-qty">${m.price}g</div>
                        <button class="btn btn-sm" onclick="buyItem('${m.name}')">Buy</button>
                    </div>
                </div>
            `).join('')}
        </div>

        <div class="card">
            <div class="card-title">Services</div>
            ${services.map(m => `
                <div class="item-row">
                    <div class="item-info">
                        <div class="item-name">${m.name}</div>
                        <div class="item-desc">${m.description}</div>
                        <div class="item-desc">${m.effect || ''}</div>
                    </div>
                    <div style="text-align:right">
                        <div class="item-qty">${m.price}g</div>
                        <button class="btn btn-sm" onclick="buyItem('${m.name}')">Buy</button>
                    </div>
                </div>
            `).join('')}
        </div>

        <div class="card">
            <div class="card-title">Other Actions</div>
            <div class="quick-nav">
                <button class="btn" onclick="listenRumors()">Listen for Rumors</button>
                <button class="btn" onclick="restBar()">Rest (free)</button>
                <button class="btn" onclick="restRoom()">Rest (room)</button>
            </div>
        </div>
    `;
}

function renderActionsBasic() {
    const el = document.getElementById('screen-actions');
    el.innerHTML = `<div class="card"><p style="color:var(--hint-color)">Unable to load actions. Use bot commands instead.</p></div>`;
}

async function buyItem(name) {
    try {
        const result = await API.post('/api/shop/buy', { item_name: name });
        Telegram.WebApp.showAlert(`Bought ${result.item}! Gold remaining: ${result.gold_remaining}`);
    } catch (e) { /* shown by API */ }
}

async function listenRumors() {
    try {
        const result = await API.post('/api/rumors/listen', {});
        if (result.rumor) {
            Telegram.WebApp.showAlert(result.rumor);
        } else {
            Telegram.WebApp.showAlert(result.message);
        }
    } catch (e) { /* shown by API */ }
}

async function restBar() {
    try {
        const result = await API.post('/api/rest', { rent_room: false });
        Telegram.WebApp.showAlert(`Rested! HP +${result.hp_restored}, Mana +${result.mana_restored}`);
    } catch (e) { /* shown by API */ }
}

async function restRoom() {
    try {
        const result = await API.post('/api/rest', { rent_room: true });
        Telegram.WebApp.showAlert(`Full rest! All HP and mana restored. Gold: ${result.gold}`);
    } catch (e) { /* shown by API */ }
}
