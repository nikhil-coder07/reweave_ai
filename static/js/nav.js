const PAGE_TITLES = {
  dashboard: 'Dashboard',
  waste: 'Waste Analyzer',
  forecast: 'Waste Forecaster',
  cutting: 'Cutting Optimizer',
  dye: 'Dye Optimizer',
  marketplace: 'Marketplace',
  analytics: 'Analytics'
};

function showPage(id, evt) {
  document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
  document.getElementById('page-' + id).classList.add('active');
  document.getElementById('page-title').textContent = PAGE_TITLES[id] || id;

  const trigger = evt?.currentTarget || document.querySelector(`.nav-item[data-page="${id}"]`);
  trigger?.classList.add('active');

  if (id === 'analytics') loadAnalytics();
  if (id === 'marketplace') loadListings();
  if (id === 'dashboard') loadDashboard();
}

document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('[data-page]').forEach(el => {
    el.addEventListener('click', (e) => showPage(el.dataset.page, e));
  });
  document.querySelectorAll('[data-auth-tab]').forEach(el => {
    el.addEventListener('click', () => switchAuthTab(el.dataset.authTab));
  });
});
