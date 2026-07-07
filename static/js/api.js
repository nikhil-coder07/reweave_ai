// Same-origin API layer. Endpoints, payload shapes and auth mechanism
// are unchanged from the original build — only presentation was redone.
const API = '';

const Store = {
  getToken: () => localStorage.getItem('rw_token') || '',
  getUser: () => JSON.parse(localStorage.getItem('rw_user') || 'null'),
  setSession(token, user){
    localStorage.setItem('rw_token', token);
    localStorage.setItem('rw_user', JSON.stringify(user));
  },
  clear(){
    localStorage.removeItem('rw_token');
    localStorage.removeItem('rw_user');
  }
};

let token = Store.getToken();
let currentUser = Store.getUser();

async function api(url, method = 'GET', body = null) {
  const opts = {
    method,
    headers: { 'Content-Type': 'application/json', 'Authorization': 'Bearer ' + token }
  };
  if (body) opts.body = JSON.stringify(body);
  const res = await fetch(API + url, opts);
  let data = {};
  try { data = await res.json(); } catch (e) { /* empty body */ }
  return { ok: res.ok, data, status: res.status };
}

// Shared markup for the loom-shuttle loading state, used across every module.
function shuttleLoader(message) {
  return `
    <div class="loading">
      <div class="shuttle-loader">
        <div class="warp"></div>
        <div class="weft"></div>
        <div class="bobbin"></div>
      </div>
      <div class="loading-text">${message}</div>
    </div>`;
}
