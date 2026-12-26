const input = document.querySelector("#coupon");
const button = document.querySelector("#searchBtn");
const notice = document.querySelector("#notice");
const results = document.querySelector("#results");
const events = document.querySelector("#events");

function showNotice(message, error = false) {
  notice.hidden = false;
  notice.textContent = message;
  notice.className = error ? "notice error" : "notice";
}
function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
}
function render(data) {
  results.hidden = false;
  document.querySelector("#resultTitle").textContent = `Coupon ${data.coupon_id}`;
  document.querySelector("#resultState").textContent = data.status || "Résultat";
  if (!data.events?.length) {
    events.innerHTML = `<p class="hint">${escapeHtml(data.message || "Aucun événement disponible.")}</p>`;
    return;
  }
  events.innerHTML = data.events.map(item => `
    <article class="event">
      <div><strong>${escapeHtml(item.home)} – ${escapeHtml(item.away)}</strong>
      <small>${escapeHtml(item.competition || "Compétition non précisée")} · ${escapeHtml(item.date || "Date non précisée")}</small></div>
      <div><b>${escapeHtml(item.selection || "Sélection non précisée")}</b><small>${escapeHtml(item.odds ? "Cote " + item.odds : "")}</small></div>
    </article>`).join("");
}
async function search() {
  const id = input.value.trim();
  if (!/^[0-9]{5,20}$/.test(id)) {
    showNotice("Veuillez saisir un numéro de coupon composé de 5 à 20 chiffres.", true);
    return;
  }
  button.disabled = true;
  button.textContent = "Recherche…";
  results.hidden = true;
  showNotice("Recherche en cours…");
  try {
    const response = await fetch(`/api/coupon/${encodeURIComponent(id)}`);
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "La recherche n'a pas abouti.");
    render(data);
    showNotice(data.message || "Recherche terminée.");
  } catch (error) {
    showNotice(error.message || "Erreur de connexion au serveur.", true);
  } finally {
    button.disabled = false;
    button.innerHTML = 'Rechercher <span>→</span>';
  }
}
button.addEventListener("click", search);
input.addEventListener("keydown", e => { if (e.key === "Enter") search(); });