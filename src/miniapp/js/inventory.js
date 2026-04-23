/**
 * Inventory screen — item list with category filter, action buttons.
 */
let inventoryData = [];
let currentFilter = 'all';

async function loadInventory() {
    showLoading();
    try {
        const data = await API.get('/api/inventory');
        inventoryData = data.items || [];
        renderInventory();
    } catch (e) {
        // error shown by API
    }
    hideLoading();
}

function renderInventory() {
    const el = document.getElementById('screen-inventory');
    const categories = ['all', ...new Set(inventoryData.map(i => i.category))];

    const filtered = currentFilter === 'all'
        ? inventoryData
        : inventoryData.filter(i => i.category === currentFilter);

    el.innerHTML = `
        <div class="filter-row">
            ${categories.map(c => `
                <button class="filter-pill ${c === currentFilter ? 'active' : ''}"
                        onclick="filterInventory('${c}')">${c.charAt(0).toUpperCase() + c.slice(1)}</button>
            `).join('')}
        </div>
        <div class="card">
            ${filtered.length === 0 ? '<p style="color:var(--hint-color)">No items</p>' :
              filtered.map(item => `
                <div class="item-row">
                    <div class="item-info">
                        <div class="item-name">${item.item_name}</div>
                        <div class="item-desc">${item.description}</div>
                    </div>
                    <div style="text-align:right">
                        <div class="item-qty">x${item.quantity}</div>
                        ${item.equippable ? `<button class="btn btn-sm" onclick="equipFromInventory(${item.id})">Equip</button>` : ''}
                    </div>
                </div>
              `).join('')}
        </div>
    `;
}

function filterInventory(category) {
    currentFilter = category;
    renderInventory();
}

async function equipFromInventory(itemId) {
    try {
        await API.post('/api/equip', { inventory_item_id: itemId });
        await loadInventory();
        Telegram.WebApp.showAlert('Item equipped!');
    } catch (e) {
        // error shown by API
    }
}
