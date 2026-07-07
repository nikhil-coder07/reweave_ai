function switchAuthTab(tab) {
  document.querySelectorAll('.auth-tab').forEach((t, i) =>
    t.classList.toggle('active', (tab === 'login' && i === 0) || (tab === 'register' && i === 1))
  );
  document.getElementById('login-form').style.display = tab === 'login' ? 'flex' : 'none';
  document.getElementById('register-form').style.display = tab === 'register' ? 'flex' : 'none';
}

async function doLogin() {
  const email = document.getElementById('login-email').value;
  const pass = document.getElementById('login-pass').value;
  const err = document.getElementById('login-error');
  err.style.display = 'none';
  try {
    const res = await fetch('/api/auth/login/', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password: pass })
    });
    const data = await res.json();
    if (!res.ok) { err.textContent = data.non_field_errors?.[0] || 'Login failed.'; err.style.display = 'block'; return; }
    token = data.tokens.access;
    currentUser = data.user;
    Store.setSession(token, currentUser);
    showApp();
  } catch (e) { err.textContent = 'Server error. Is Django running?'; err.style.display = 'block'; }
}

async function doRegister() {
  const err = document.getElementById('reg-error');
  err.style.display = 'none';
  const body = {
    email: document.getElementById('reg-email').value,
    password: document.getElementById('reg-pass').value,
    full_name: document.getElementById('reg-name').value,
    factory_name: document.getElementById('reg-factory').value,
    factory_location: document.getElementById('reg-loc').value,
    factory_type: document.getElementById('reg-type').value,
  };
  try {
    const res = await fetch('/api/auth/register/', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body)
    });
    const data = await res.json();
    if (!res.ok) { err.textContent = JSON.stringify(data); err.style.display = 'block'; return; }
    token = data.tokens.access;
    currentUser = data.user;
    Store.setSession(token, currentUser);
    showApp();
  } catch (e) { err.textContent = 'Server error.'; err.style.display = 'block'; }
}

function doLogout() {
  token = ''; currentUser = null;
  Store.clear();
  document.getElementById('app-screen').style.display = 'none';
  document.getElementById('auth-screen').style.display = 'flex';
}

function showApp() {
  document.getElementById('auth-screen').style.display = 'none';
  document.getElementById('app-screen').style.display = 'block';
  document.getElementById('sidebar-factory').textContent = '🏭 ' + (currentUser?.factory_name || 'My Factory');
  document.getElementById('sidebar-loc').textContent = currentUser?.factory_location || '';
  loadDashboard();
}
