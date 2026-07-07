async function runForecast() {
  const el = document.getElementById('forecast-result');
  const err = document.getElementById('forecast-error');
  err.style.display = 'none';
  el.innerHTML = shuttleLoader('Running forecast model…');

  const r = await api('/api/waste/forecast/', 'POST', {
    product_type: document.getElementById('f-product').value,
    fabric_type: document.getElementById('f-fabric').value,
    order_quantity: parseInt(document.getElementById('f-qty').value),
    cloth_width_cm: parseInt(document.getElementById('f-width').value),
    start_date: document.getElementById('f-date').value,
  });

  if (!r.ok) { err.textContent = r.data.error || JSON.stringify(r.data); err.style.display = 'block'; el.innerHTML = ''; return; }

  const d = r.data.result;
  const rateColor = d.waste_rate_pct < 8 ? 'var(--loom)' : d.waste_rate_pct < 15 ? 'var(--turmeric)' : 'var(--madder)';

  let html = `
    <div class="tile-row cols-3 stagger">
      <div class="tile"><b style="color:var(--turmeric)">${d.total_waste_kg} kg</b><span>Total predicted waste</span></div>
      <div class="tile"><b style="color:${rateColor}">${d.waste_rate_pct}%</b><span>Waste rate</span></div>
      <div class="tile"><b style="color:var(--indigo)">${d.total_fabric_kg} kg</b><span>Total fabric needed</span></div>
    </div>`;

  const cols = ['var(--loom)', 'var(--indigo)', 'var(--turmeric)', 'var(--madder)'];
  html += `<div class="stagger">` + d.categories.map((c, i) => `
      <div class="breakdown-row">
        <div class="breakdown-head">
          <span class="label">${c.type}</span>
          <span class="val" style="color:${cols[i % cols.length]}">${c.amount} kg (${c.pct}%)</span>
        </div>
        <div class="breakdown-track"><div class="breakdown-fill" style="background:${cols[i % cols.length]}" data-w="${c.pct}"></div></div>
        <div class="breakdown-reuse">♻️ Reuse: ${c.reuse}</div>
      </div>`).join('') + `</div>`;

  html += `
    <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px;">
      <span class="chip chip-blue">💧 ${d.water_at_risk} at risk</span>
      <span class="chip chip-amber">🌿 ${d.co2_at_risk} at risk</span>
    </div>
    <div class="ai-box"><div class="ai-label"><span class="ai-dot"></span>ML Recommendation</div>${d.tip}</div>`;

  el.innerHTML = html;
  requestAnimationFrame(() => {
    document.querySelectorAll('.breakdown-fill').forEach(f => f.style.width = f.dataset.w + '%');
  });
}
