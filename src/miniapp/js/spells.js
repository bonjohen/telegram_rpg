/**
 * Spells screen — spell list with cost/charges (placeholder for Phase 4 cast buttons).
 */
async function loadSpells() {
    showLoading();
    try {
        const char = await API.get('/api/character/me');
        renderSpells(char.spells || []);
    } catch (e) {
        // error shown by API
    }
    hideLoading();
}

function renderSpells(spells) {
    const el = document.getElementById('screen-spells');

    el.innerHTML = `
        <div class="card">
            <div class="card-title">Spells</div>
            ${spells.length === 0 ? '<p style="color:var(--hint-color)">No spells known</p>' :
              spells.map(s => `
                  <div class="item-row">
                      <div class="item-info">
                          <div class="item-name">${s.name}</div>
                          <div class="item-desc">${s.description}</div>
                          <div class="item-desc">Cost: ${s.mana_cost} mana | Target: ${s.target_type}</div>
                      </div>
                  </div>
              `).join('')}
        </div>
    `;
}
