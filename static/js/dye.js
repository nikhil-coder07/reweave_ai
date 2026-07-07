async function runDye() {
  const el = document.getElementById('dye-result');
  const err = document.getElementById('dye-error');
  err.style.display = 'none';
  el.innerHTML = shuttleLoader('Computing optimal formula…');

  const r = await api('/api/dye/formula/', 'POST', {
    current_color: document.getElementById('d-current').value,
    target_color: document.getElementById('d-target').value,
    fiber_type: document.getElementById('d-fiber').value,
    batch_weight_kg: parseFloat(document.getElementById('d-weight').value),
  });

  if (!r.ok) { err.textContent = r.data.error || 'Formula failed.'; err.style.display = 'block'; el.innerHTML = ''; return; }

  const ai = r.data.result;
  el.innerHTML = `<div class="stagger">` + (ai.formula || []).map(f => `
      <div class="result-block" style="display:flex;justify-content:space-between;align-items:center;">
        <div><div style="font-size:13px;font-weight:500;">${f.dye}</div><div style="font-size:11px;color:var(--ink-dim);">${f.purpose}</div></div>
        <span class="chip chip-amber">${f.amount}</span>
      </div>`).join('') + `</div>` +
    `<div class="tile-row cols-2">
      <div class="tile"><b style="color:var(--indigo)">${ai.water || '—'}</b><span>Water per batch</span></div>
      <div class="tile"><b style="color:var(--turmeric)">${ai.temp || '—'}</b><span>Temperature</span></div>
    </div>
    <div style="display:flex;gap:8px;flex-wrap:wrap;">
      <span class="chip chip-green">⚗️ ${ai.chemical_saved || '—'} less chemical</span>
      <span class="chip chip-blue">💧 ${ai.water_saved || '—'} water saved</span>
    </div>`;
}
