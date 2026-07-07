async function runWaste() {
  const el = document.getElementById('waste-result');
  const err = document.getElementById('waste-error');
  err.style.display = 'none';
  el.innerHTML = shuttleLoader('Running local ML model…');

  const r = await api('/api/waste/analyze/', 'POST', {
    fabric_type: document.getElementById('w-fabric').value,
    condition: document.getElementById('w-cond').value,
    quantity_kg: parseFloat(document.getElementById('w-qty').value),
    gsm: parseFloat(document.getElementById('w-gsm').value),
    weave_type: document.getElementById('w-weave').value,
    fiber_ratio: document.getElementById('w-fiber').value,
    current_color: document.getElementById('w-color').value,
    color_family: document.getElementById('w-colorfam').value,
    usable_area_percentage: parseFloat(document.getElementById('w-usable').value),
    industry_type: document.getElementById('w-industry').value,
  });

  if (!r.ok) { err.textContent = r.data.error || JSON.stringify(r.data); err.style.display = 'block'; el.innerHTML = ''; return; }

  const ai = r.data.result;
  const products = [
    ai.recommended_product_1, ai.recommended_product_2, ai.recommended_product_3,
    ai.recommended_product_4, ai.recommended_product_5
  ];
  const cols = ['var(--loom)', 'var(--indigo)', 'var(--turmeric)', 'var(--madder)', '#a78bfa'];

  el.innerHTML = `
    <div class="score-hero stagger">
      <b>${ai.manufacturability_score}</b>
      <span>Manufacturability Score / 100</span>
    </div>` +
    `<div class="stagger">` +
    products.map((p, i) => `
      <div class="result-block rank-row">
        <div style="display:flex;align-items:center;gap:10px;">
          <span class="rank-num" style="color:${cols[i]};">#${i + 1}</span>
          <span style="font-size:13px;font-weight:500;">${p}</span>
        </div>
      </div>`).join('') +
    `</div>
    <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:12px;">
      <span class="chip chip-blue">Blend: ${ai.optimal_blend_ratio}</span>
      <span class="chip chip-green">💧 ${ai.water_saved}</span>
      <span class="chip chip-amber">🌿 ${ai.co2_saved}</span>
    </div>`;
}
