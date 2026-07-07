async function loadAnalytics() {
  const r = await api('/api/analytics/summary/');
  if (!r.ok) return;
  const d = r.data;

  animateCount('a-analyses', d.total_analyses);
  animateCount('a-waste', d.total_waste_kg, ' kg');
  animateCount('a-cutting', d.cutting_runs);
  animateCount('a-listings', d.listings);

  const el = document.getElementById('analytics-history');
  const scoreColor = d.circular_score >= 85 ? 'var(--loom)' : d.circular_score >= 65 ? 'var(--turmeric)' : 'var(--madder)';

  el.innerHTML = `
    <div class="impact-grid stagger">
      <div class="impact-tile"><b style="color:var(--indigo)">${d.water_saved}</b><span>💧 Water saved</span></div>
      <div class="impact-tile"><b style="color:var(--loom)">${d.co2_saved}</b><span>🌿 CO₂ reduced</span></div>
      <div class="impact-tile"><b style="color:var(--turmeric)">${d.energy_saved}</b><span>⚡ Energy saved</span></div>
      <div class="impact-tile"><b style="color:var(--madder)">${d.landfill_saved}</b><span>🏭 Landfill saved</span></div>
    </div>

    <div class="score-analytics-grid">
      <div class="circular-score-card">
        <div class="big" style="color:${scoreColor}">${d.circular_score}</div>
        <div class="caption">Circular Score / 100</div>
        <div class="label" style="color:${scoreColor}">${d.circular_score_label}</div>
        <div class="track"><div class="fill" id="circular-fill" style="background:${scoreColor}"></div></div>
      </div>
      <div class="history-panel">
        <div class="head">RECENT WASTE ANALYSES</div>
        ${!d.recent_waste.length
          ? '<div style="color:var(--ink-muted);font-size:13px;">No analyses yet — run your first one!</div>'
          : d.recent_waste.map(w => `
            <div class="history-row">
              <div>
                <div class="name">${w.fabric} — ${w.qty}kg</div>
                <div class="meta">Top: ${w.products[0]} · Score: ${w.score}/100</div>
              </div>
              <div class="right">
                <div style="color:var(--loom);">💧 ${w.water}</div>
                <div style="color:var(--turmeric);">🌿 ${w.co2}</div>
              </div>
            </div>`).join('')}
      </div>
    </div>`;

  requestAnimationFrame(() => {
    const fill = document.getElementById('circular-fill');
    if (fill) fill.style.width = d.circular_score + '%';
  });
}
