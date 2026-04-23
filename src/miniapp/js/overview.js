/**
 * Overview screen — name, archetype, HP, mana, gold, conditions, equipped, quick-nav.
 */
async function loadOverview() {
    showLoading();
    try {
        const char = await API.get('/api/character/me');
        renderOverview(char);
    } catch (e) {
        // error already shown by API client
    }
    hideLoading();
}

function renderOverview(char) {
    const el = document.getElementById('screen-overview');

    const hpPct = Math.round((char.hp / char.max_hp) * 100);
    const manaPct = Math.round((char.mana / char.max_mana) * 100);

    const conditions = (char.conditions || []).map(c => c.condition_name).join(', ') || 'None';
    const equipped = (char.equipped || []).map(e => `${e.slot}: ${e.item_name}`).join(', ') || 'Nothing equipped';

    el.innerHTML = `
        <div class="card">
            <h2>${char.name}</h2>
            <p style="color: var(--hint-color)">${char.archetype.charAt(0).toUpperCase() + char.archetype.slice(1)}</p>
        </div>

        <div class="card">
            <div class="card-title">Vitals</div>
            <div class="stats-row">
                <div class="stat-box">
                    <div class="stat-value" style="color:#e74c3c">${char.hp}/${char.max_hp}</div>
                    <div class="stat-label">HP</div>
                    <div class="bar-container"><div class="bar-fill bar-hp" style="width:${hpPct}%"></div></div>
                </div>
                <div class="stat-box">
                    <div class="stat-value" style="color:#3498db">${char.mana}/${char.max_mana}</div>
                    <div class="stat-label">Mana</div>
                    <div class="bar-container"><div class="bar-fill bar-mana" style="width:${manaPct}%"></div></div>
                </div>
                <div class="stat-box">
                    <div class="stat-value" style="color:#f1c40f">${char.gold}</div>
                    <div class="stat-label">Gold</div>
                </div>
            </div>
        </div>

        <div class="card">
            <div class="card-title">Conditions</div>
            <p>${conditions}</p>
        </div>

        <div class="card">
            <div class="card-title">Equipped</div>
            <p>${equipped}</p>
        </div>

        <div class="card">
            <div class="card-title">Quick Navigation</div>
            <div class="quick-nav">
                <button class="btn" onclick="switchTab('inventory')">Inventory</button>
                <button class="btn" onclick="switchTab('equipment')">Equipment</button>
                <button class="btn" onclick="switchTab('skills')">Skills</button>
                <button class="btn" onclick="switchTab('spells')">Spells</button>
                <button class="btn" onclick="switchTab('actions')">Actions</button>
            </div>
        </div>
    `;
}

function switchTab(name) {
    document.querySelectorAll('.tab').forEach(t => {
        t.classList.toggle('active', t.dataset.screen === name);
    });
    document.querySelectorAll('.screen').forEach(s => {
        s.classList.toggle('active', s.id === 'screen-' + name);
    });
    // Trigger load for the target screen
    if (name === 'inventory') loadInventory();
    else if (name === 'equipment') loadEquipment();
    else if (name === 'skills') loadSkills();
    else if (name === 'spells') loadSpells();
    else if (name === 'actions') loadActions();
}
