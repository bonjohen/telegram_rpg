/**
 * Skills screen — skill list with modifiers (placeholder for Phase 4 roll buttons).
 */
async function loadSkills() {
    showLoading();
    try {
        const char = await API.get('/api/character/me');
        renderSkills(char.skills || []);
    } catch (e) {
        // error shown by API
    }
    hideLoading();
}

function renderSkills(skills) {
    const el = document.getElementById('screen-skills');

    el.innerHTML = `
        <div class="card">
            <div class="card-title">Skills</div>
            ${skills.length === 0 ? '<p style="color:var(--hint-color)">No skills</p>' :
              skills.map(s => {
                  const totalMod = s.modifier + s.base_modifier;
                  const modStr = totalMod >= 0 ? `+${totalMod}` : `${totalMod}`;
                  return `
                      <div class="item-row">
                          <div class="item-info">
                              <div class="item-name">${s.name}</div>
                              <div class="item-desc">${s.description}</div>
                          </div>
                          <div class="stat-value" style="font-size:16px">${modStr}</div>
                      </div>
                  `;
              }).join('')}
        </div>
    `;
}
