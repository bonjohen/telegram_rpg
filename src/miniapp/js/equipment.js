/**
 * Equipment screen — slot display with equip/unequip.
 */
const SLOTS = ['main_hand', 'off_hand', 'armor', 'accessory'];

async function loadEquipment() {
    showLoading();
    try {
        const char = await API.get('/api/character/me');
        renderEquipment(char.equipped || []);
    } catch (e) {
        // error shown by API
    }
    hideLoading();
}

function renderEquipment(equipped) {
    const el = document.getElementById('screen-equipment');
    const equippedMap = {};
    equipped.forEach(e => { equippedMap[e.slot] = e; });

    el.innerHTML = `
        <div class="card">
            <div class="card-title">Equipment Slots</div>
            ${SLOTS.map(slot => {
                const item = equippedMap[slot];
                const slotLabel = slot.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase());
                return `
                    <div class="slot-row">
                        <div>
                            <div class="slot-name">${slotLabel}</div>
                            <div class="${item ? 'slot-item' : 'slot-empty'}">
                                ${item ? item.item_name : 'Empty'}
                            </div>
                        </div>
                        ${item ? `<button class="btn btn-sm btn-danger" onclick="unequipSlot('${slot}')">Unequip</button>` : ''}
                    </div>
                `;
            }).join('')}
        </div>
    `;
}

async function unequipSlot(slot) {
    try {
        await API.post('/api/unequip', { slot });
        await loadEquipment();
        Telegram.WebApp.showAlert('Item unequipped!');
    } catch (e) {
        // error shown by API
    }
}
