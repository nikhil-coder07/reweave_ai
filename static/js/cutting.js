const SILHOUETTES = {
  'T-Shirt': `<svg viewBox="0 0 200 220" width="180" height="198">
    <path d="M70 20 L80 10 L120 10 L130 20 L160 35 L175 65 L150 80 L140 65 L140 200 L60 200 L60 65 L50 80 L25 65 L40 35 Z"
      fill="none" stroke="var(--loom)" stroke-width="3" stroke-linejoin="round"/>
    <line x1="80" y1="10" x2="80" y2="25" stroke="var(--loom)" stroke-width="2" opacity="0.5"/>
    <line x1="120" y1="10" x2="120" y2="25" stroke="var(--loom)" stroke-width="2" opacity="0.5"/>
  </svg>`,
  'Trouser': `<svg viewBox="0 0 200 240" width="170" height="204">
    <path d="M55 10 L145 10 L150 60 L135 230 L108 230 L100 90 L92 230 L65 230 L50 60 Z"
      fill="none" stroke="var(--indigo)" stroke-width="3" stroke-linejoin="round"/>
    <line x1="55" y1="10" x2="145" y2="10" stroke="var(--indigo)" stroke-width="2" opacity="0.5"/>
  </svg>`,
  'Jacket': `<svg viewBox="0 0 200 230" width="180" height="207">
    <path d="M65 15 L75 8 L100 18 L125 8 L135 15 L170 35 L185 75 L155 90 L145 70 L145 215 L55 215 L55 70 L45 90 L15 75 L30 35 Z"
      fill="none" stroke="var(--turmeric)" stroke-width="3" stroke-linejoin="round"/>
    <line x1="100" y1="18" x2="100" y2="215" stroke="var(--turmeric)" stroke-width="1.5" opacity="0.4"/>
  </svg>`,
  'Bag': `<svg viewBox="0 0 180 200" width="160" height="178">
    <path d="M35 60 L35 180 L145 180 L145 60 Z" fill="none" stroke="var(--madder)" stroke-width="3" stroke-linejoin="round"/>
    <path d="M55 60 C55 25, 125 25, 125 60" fill="none" stroke="var(--madder)" stroke-width="3"/>
  </svg>`,
  'Insulation Panel': `<svg viewBox="0 0 180 140" width="180" height="140">
    <rect x="20" y="20" width="140" height="100" fill="none" stroke="#a78bfa" stroke-width="3" rx="4"/>
    <line x1="20" y1="70" x2="160" y2="70" stroke="#a78bfa" stroke-width="1.5" opacity="0.4" stroke-dasharray="4 4"/>
  </svg>`,
};

function renderSilhouette(key) {
  const card = document.getElementById('silhouette-card');
  const el = document.getElementById('silhouette-result');
  const svg = SILHOUETTES[key];
  if (!svg) { card.style.display = 'none'; return; }
  card.style.display = 'flex';
  el.innerHTML = `<div class="silhouette-wrap">
    <div class="silhouette-frame">${svg}</div>
    <div style="font-size:12px;color:var(--ink-dim);margin-top:10px;">${key} — assembled from the pieces shown above</div>
  </div>`;
}

async function runCutting() {
  const el = document.getElementById('cutting-result');
  const err = document.getElementById('cutting-error');
  err.style.display = 'none';
  el.innerHTML = shuttleLoader('Running nesting algorithm…');

  const lengthCm = parseFloat(document.getElementById('c-len').value);
  const widthCm = parseFloat(document.getElementById('c-wid').value);
  const r = await api('/api/cutting/optimize/', 'POST', {
    length_cm: lengthCm,
    width_cm: widthCm,
    pattern_type: document.getElementById('c-pattern').value,
    goal: document.getElementById('c-goal').value,
  });

  if (!r.ok) { err.textContent = r.data.error || JSON.stringify(r.data); err.style.display = 'block'; el.innerHTML = ''; return; }

  const ai = r.data.result;
  const cols = ['#3ecf7e', '#6c8ee8', '#e2a940', '#d1642f', '#a78bfa', '#1ec98a', '#7ea6ff', '#f0c168'];

  const svgW = 560, svgH = Math.max(180, (lengthCm / widthCm) * svgW);
  const scale = svgW / widthCm;
  const pieces = (ai.pieces || []).map((p, i) => {
    const x = p.x * scale, y = p.y * scale;
    const w = p.width * scale, h = p.height * scale;
    const col = cols[i % cols.length];
    return `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${col}" opacity="0.9" stroke="#0a0d09" stroke-width="1" rx="2"/>
            <text x="${x + w / 2}" y="${y + h / 2}" font-size="9" fill="#0a0d09" text-anchor="middle" dominant-baseline="middle" font-weight="600">${p.name.length > 14 ? p.name.slice(0, 12) + '…' : p.name}${p.rotated ? ' ↻' : ''}</text>`;
  }).join('');

  const svgHCapped = Math.min(svgH, 420);
  const layoutSvg = `<div class="layout-svg-wrap"><svg viewBox="0 0 ${svgW} ${svgH}" width="100%" height="${svgHCapped}">${pieces}</svg></div>`;

  const unplacedHtml = (ai.unplaced && ai.unplaced.length)
    ? `<div class="field-error" style="display:block;margin-top:10px;">⚠️ Could not fit: ${ai.unplaced.join(', ')}</div>` : '';

  el.innerHTML = `
    <div class="layout-meta">Pattern matched: <b style="color:var(--ink);">${ai.pattern_matched}</b> · Cloth: ${lengthCm}×${widthCm}cm</div>
    ${layoutSvg}
    ${unplacedHtml}
    <div class="layout-stats">
      <div class="item"><b style="color:var(--loom)">${ai.yield || '—'}</b><span>Yield</span></div>
      <div class="item"><b style="color:var(--turmeric)">${ai.waste_pct || '—'}</b><span>Waste</span></div>
      <div class="item"><b style="color:var(--indigo)">${ai.total_pieces}/${ai.total_required}</b><span>Pieces placed</span></div>
    </div>
    <div class="ai-box"><div class="ai-label"><span class="ai-dot"></span>AI Tip</div>${ai.tip || ai.instructions || ''}</div>`;

  renderSilhouette(ai.silhouette_key || ai.pattern_matched);
}
