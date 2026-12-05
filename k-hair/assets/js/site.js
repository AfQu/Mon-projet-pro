/* K-hair — comportements communs : menu mobile, révélations, panier, envoi Brevo */
(function () {
  document.documentElement.classList.remove("no-js");

  // Menu mobile
  const toggle = document.querySelector(".nav-toggle");
  const nav = document.getElementById("nav");
  if (toggle && nav) {
    toggle.addEventListener("click", () => {
      const open = nav.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", String(open));
    });
    nav.addEventListener("click", (e) => { if (e.target.closest("a")) { nav.classList.remove("is-open"); toggle.setAttribute("aria-expanded", "false"); } });
  }

  // Révélations au défilement
  const els = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window) {
    const io = new IntersectionObserver((entries) => entries.forEach((en) => { if (en.isIntersecting) { en.target.classList.add("is-in"); io.unobserve(en.target); } }), { rootMargin: "0px 0px -8% 0px" });
    els.forEach((el) => io.observe(el));
  } else els.forEach((el) => el.classList.add("is-in"));

  // Stockage local sûr
  const store = {
    get(k, d) { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
    set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* navigation privée */ } }
  };

  // Panier (1 abonnement à la fois dans le MVP)
  function cartCount() { const c = store.get("khair-cart", null); document.querySelectorAll(".cart-count").forEach((n) => (n.textContent = c ? "1" : "")); }
  cartCount();

  // Toast
  function toast(msg) {
    let t = document.querySelector(".toast");
    if (!t) { t = document.createElement("div"); t.className = "toast"; t.setAttribute("role", "status"); document.body.appendChild(t); }
    t.textContent = msg; t.classList.add("is-on");
    clearTimeout(t._h); t._h = setTimeout(() => t.classList.remove("is-on"), 3600);
  }

  /* Envoi vers Brevo (même méthode que le site Affaires Québec).
     fields : objet { EMAIL, PRENOM, ... } ; les noms doivent exister dans le formulaire Brevo.
     Sans URL configurée : mode démo, on garde la donnée dans le navigateur. */
  async function sendToBrevo(action, fields) {
    const log = store.get("khair-demo-submissions", []);
    if (!action) {
      log.push({ at: new Date().toISOString(), ...fields });
      store.set("khair-demo-submissions", log);
      await new Promise((r) => setTimeout(r, 650));
      return { ok: true, demo: true };
    }
    const fd = new FormData();
    Object.entries(fields).forEach(([k, v]) => fd.append(k, v == null ? "" : String(v)));
    fd.append("locale", "fr");
    fd.append("email_address_check", "");
    const ctrl = new AbortController(); const timer = setTimeout(() => ctrl.abort(), 15000);
    try {
      const res = await fetch(action + (action.includes("?") ? "&" : "?") + "isAjax=1", { method: "POST", body: fd, signal: ctrl.signal });
      let data = null; try { data = await res.json(); } catch (e) { /* réponse non JSON */ }
      if (!res.ok || (data && data.success === false)) return { ok: false, message: (data && data.message) || "Envoi refusé." };
      return { ok: true };
    } catch (e) {
      return { ok: false, message: e.name === "AbortError" ? "Le serveur met trop de temps à répondre." : "Pas de connexion." };
    } finally { clearTimeout(timer); }
  }

  const isEmail = (v) => /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(String(v).trim());

  window.KH = { store, toast, sendToBrevo, isEmail, cartCount };
})();
