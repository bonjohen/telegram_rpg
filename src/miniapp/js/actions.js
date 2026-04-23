/**
 * Actions screen — placeholder for context-aware actions (Phase 3+).
 */
async function loadActions() {
    const el = document.getElementById('screen-actions');

    el.innerHTML = `
        <div class="card">
            <div class="card-title">Inn Actions</div>
            <p style="color:var(--hint-color)">Actions will be available in a future update.</p>
            <p style="color:var(--hint-color);margin-top:8px">For now, use bot commands in the group chat:</p>
            <div style="margin-top:12px">
                <div class="item-row"><div class="item-name">/look</div><div class="item-desc">Survey the inn</div></div>
                <div class="item-row"><div class="item-name">/status</div><div class="item-desc">Check your vitals</div></div>
                <div class="item-row"><div class="item-name">/help</div><div class="item-desc">See all commands</div></div>
            </div>
        </div>
    `;
}
