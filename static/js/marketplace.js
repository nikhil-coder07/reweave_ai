async function runMarket() {
  const el = document.getElementById('market-result');
  const err = document.getElementById('market-error');
  err.style.display = 'none';
  el.innerHTML = shuttleLoader('Running matching algorithm…');

  const r = await api('/api/marketplace/listings/', 'POST', {
    material_type: document.getElementById('m-type').value,
    quantity_kg: parseFloat(document.getElementById('m-qty').value),
    price_per_kg: parseFloat(document.getElementById('m-price').value),
    location: document.getElementById('m-loc').value,
    description: document.getElementById('m-desc').value,
  });

  if (!r.ok) { err.textContent = r.data.error || JSON.stringify(r.data); err.style.display = 'block'; el.innerHTML = ''; return; }

  const matches = r.data.result.matches || [];
  const tip = r.data.result.tip || '';

  if (!matches.length) {
    el.innerHTML = `<div class="empty"><div class="empty-icon">🔍</div>No strong matches found yet. Try adjusting material type or price.</div>`;
    return;
  }

  el.innerHTML = `<div class="stagger">` + matches.map((m) => {
    const score = m.score || 0;
    const color = score >= 80 ? 'var(--loom)' : score >= 55 ? 'var(--turmeric)' : 'var(--madder)';
    const bd = m.breakdown || {};
    const bars = [
      { label: 'Material', val: bd.material || 0, max: 40, color: 'var(--loom)' },
      { label: 'Price', val: bd.price || 0, max: 25, color: 'var(--indigo)' },
      { label: 'Quantity', val: bd.quantity || 0, max: 20, color: 'var(--turmeric)' },
      { label: 'Location', val: bd.location || 0, max: 15, color: 'var(--madder)' },
    ];
    const barsHtml = bars.map(b => `
      <div class="match-bar-row">
        <span class="lbl">${b.label}</span>
        <div class="match-bar-track"><div class="match-bar-fill" style="background:${b.color}" data-w="${(b.val / b.max) * 100}"></div></div>
        <span class="match-bar-val" style="color:${b.color}">${b.val}/${b.max}</span>
      </div>`).join('');

    return `
      <div class="result-block match-block">
        <div class="match-head">
          <div>
            <div style="font-size:13px;font-weight:600;">${m.buyer}</div>
            <div style="font-size:11px;color:var(--ink-muted);margin-top:2px;">📍 ${m.location}</div>
          </div>
          <div class="match-score"><b style="color:${color}">${m.match_pct}</b><span>match</span></div>
        </div>
        <div style="font-size:11px;color:var(--ink-dim);margin-bottom:8px;">
          Needs: <b style="color:var(--ink);">${m.need}</b> · Budget: <b style="color:var(--turmeric);">${m.offer_price}</b>
        </div>
        ${barsHtml}
      </div>`;
  }).join('') + `</div>` +
    `<div class="ai-box" style="margin-top:10px;">
      <div class="ai-label"><span class="ai-dot"></span>Matching Engine Tip</div>
      ${tip}
    </div>`;

  requestAnimationFrame(() => {
    document.querySelectorAll('.match-bar-fill').forEach(f => f.style.width = f.dataset.w + '%');
  });

  loadListings();
}

async function loadListings() {
  const el = document.getElementById('all-listings');
  const [lr, dr] = await Promise.all([
    api('/api/marketplace/listings/'),
    api('/api/marketplace/demand/'),
  ]);

  let html = '';

  if (lr.ok && lr.data.count) {
    html += `<div class="listing-section-label">Active Sell Listings</div>`;
    html += `<div class="listing-grid">` + lr.data.listings.map(l => `
        <div class="result-block" style="margin:0;">
          <div style="font-size:13px;font-weight:500;margin-bottom:4px;">${l.material_type}</div>
          <div style="font-size:11px;color:var(--ink-dim);margin-bottom:8px;">${l.quantity_kg}kg · ${l.location}</div>
          <span class="chip chip-amber">₹${l.price_per_kg}/kg</span>
        </div>`).join('') + `</div>`;
  }

  if (dr.ok && dr.data.count) {
    html += `<div class="listing-section-label">Active Buy Demand (${dr.data.count} buyers looking)</div>`;
    html += `<div class="listing-grid">` + dr.data.demands.map(d => `
        <div class="result-block" style="margin:0;border-color:rgba(62,207,126,0.2);">
          <div style="font-size:13px;font-weight:500;margin-bottom:4px;">${d.buyer_name}</div>
          <div style="font-size:11px;color:var(--ink-dim);margin-bottom:6px;">Needs: ${d.material_needed} · ${d.min_quantity_kg}–${d.max_quantity_kg || '?'}kg</div>
          <div style="font-size:11px;color:var(--ink-dim);margin-bottom:8px;">📍 ${d.location}</div>
          <span class="chip chip-green">Budget: ₹${d.max_price_per_kg}/kg</span>
        </div>`).join('') + `</div>`;
  }

  el.innerHTML = html || '<div class="empty"><div class="empty-icon">📭</div>No listings yet</div>';
}
