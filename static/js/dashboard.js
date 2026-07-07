async function loadDashboard() {
  const r = await api('/api/analytics/summary/');
  if (!r.ok) return;
  const d = r.data;

  animateCount('d-analyses', d.total_analyses);
  animateCount('d-waste', d.total_waste_kg, ' kg');
  animateCount('d-cutting', d.cutting_runs);
  animateCount('d-dye', d.dye_formulas);

  const el = document.getElementById('dash-recent');
  if (!d.recent_waste.length) {
    el.innerHTML = '<div class="empty"><div class="empty-icon">📭</div>No analyses yet. Run your first one!</div>';
  } else {
    el.innerHTML = d.recent_waste.map(w => `
      <div class="result-block">
        <div style="display:flex;justify-content:space-between;align-items:center;">
          <span style="font-size:13px;font-weight:500;">${w.fabric} — ${w.qty}kg</span>
          <span class="chip chip-green">💧 ${w.water || '—'}</span>
        </div>
        <div style="font-size:11px;color:var(--ink-muted);margin-top:3px;">${new Date(w.date).toLocaleDateString('en-IN')}</div>
      </div>`).join('');
  }

  document.getElementById('dash-profile').innerHTML = `
    <div class="result-block"><div style="font-size:13px;font-weight:500;">👤 ${currentUser.full_name}</div><div style="font-size:11px;color:var(--ink-muted);">${currentUser.email}</div></div>
    <div class="result-block"><div style="font-size:12px;color:var(--ink-dim);">Factory</div><div style="font-size:13px;font-weight:500;">${d.factory}</div></div>
    <div class="result-block"><div style="font-size:12px;color:var(--ink-dim);">Location</div><div style="font-size:13px;">${d.location}</div></div>
    <div class="result-block"><div style="font-size:12px;color:var(--ink-dim);">Listings Posted</div><div style="font-size:13px;">${d.listings}</div></div>`;
}

// Small count-up animation for stat numbers — purely cosmetic, no data change.
function animateCount(id, target, suffix = '') {
  const el = document.getElementById(id);
  if (!el) return;
  const num = parseFloat(target) || 0;
  const isInt = Number.isInteger(num);
  const duration = 600;
  const start = performance.now();
  function tick(now) {
    const p = Math.min(1, (now - start) / duration);
    const eased = 1 - Math.pow(1 - p, 3);
    const val = num * eased;
    el.textContent = (isInt ? Math.round(val) : val.toFixed(1)) + suffix;
    if (p < 1) requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
}
