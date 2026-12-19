/* Aviso de mantenimiento para la web de CheatSweep.
 *
 * La web vive en GitHub Pages y su backend en otro dominio, asi que consulta el estado en la
 * nube de SentinelBan (mismo dueno, mismo interruptor) y, si esta en mantenimiento, tapa la
 * pagina con el mismo cartel. El estado se lee de /v1/public/maintenance (CORS habilitado para
 * gnao20.github.io).
 *
 * Recordatorio: los comentarios van sin tildes; los textos que ve el usuario, con tildes.
 */
(function () {
  var API = "https://sentinelban.duckdns.org/v1/public/maintenance";
  var EVERY = 15000;
  var box = null;

  var T = {
    es: {
      title: "Servicio en mantenimiento",
      note: "Estamos aplicando mejoras y arreglos. Volvemos en breve.",
      soon: "Volvemos en unos minutos.",
      eta: "Tiempo estimado: ",
      h: " h ", min: " min ", s: " s"
    },
    en: {
      title: "Service under maintenance",
      note: "We are applying improvements and fixes. Back shortly.",
      soon: "Back in a few minutes.",
      eta: "Estimated time: ",
      h: " h ", min: " min ", s: " s"
    }
  };
  // Idioma: ?lang= > localStorage cs_lang > navegador > es (misma logica que la web).
  function lang() {
    try {
      var m = (location.search || "").match(/[?&]lang=([a-zA-Z-]+)/);
      if (m) return m[1].toLowerCase().slice(0, 2) === "en" ? "en" : "es";
      var s = (localStorage.getItem("cs_lang") || "").toLowerCase();
      if (s.slice(0, 2) === "en") return "en";
    } catch (e) { }
    return (navigator.language || "").toLowerCase().slice(0, 2) === "en" ? "en" : "es";
  }

  function esc(s) {
    var d = document.createElement("div");
    d.textContent = s == null ? "" : String(s);
    return d.innerHTML;
  }

  function countdown(until, t) {
    var x = until ? Date.parse(until) : NaN;
    var s = isNaN(x) ? 0 : Math.floor((x - Date.now()) / 1000);
    if (s <= 0) return t.soon;
    var h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), sec = s % 60;
    return t.eta + (h ? h + t.h : "") + m + t.min + (sec < 10 ? "0" : "") + sec + t.s;
  }

  function show(msg, until) {
    if (box) return;
    var t = T[lang()];
    box = document.createElement("div");
    box.id = "cs-maint-overlay";
    box.setAttribute("role", "alertdialog");
    box.innerHTML =
      "<style>" +
      "#cs-maint-overlay{position:fixed;inset:0;z-index:2147483647;display:flex;align-items:center;" +
      "justify-content:center;padding:24px;color:#d8dee9;font-family:'Segoe UI',Tahoma,Geneva,Verdana,sans-serif;" +
      "background:radial-gradient(1200px 720px at 50% -8%,rgba(76,175,80,.16),transparent 60%)," +
      "linear-gradient(180deg,rgba(6,9,13,.88),rgba(6,9,13,.97))}" +
      "#cs-maint-overlay .cs-card{max-width:640px;width:100%;text-align:center;background:rgba(18,23,32,.85);" +
      "border:1px solid rgba(46,58,76,.8);border-radius:8px;padding:38px 26px;" +
      "backdrop-filter:blur(9px);box-shadow:0 24px 70px rgba(0,0,0,.55)}" +
      "#cs-maint-overlay .cs-logo{font-size:1.6em;font-weight:700;color:#4caf50;margin:0 0 10px}" +
      "#cs-maint-overlay h1{font-size:clamp(22px,4.5vw,30px);margin:0 0 12px;line-height:1.2;color:#fff}" +
      "#cs-maint-overlay .cs-msg{margin:0 0 18px;font-size:17px}" +
      "#cs-maint-overlay .cs-eta{display:inline-flex;align-items:center;gap:10px;margin:0 0 6px;" +
      "background:rgba(12,16,22,.9);border:1px solid rgba(76,175,80,.45);border-radius:999px;" +
      "padding:10px 18px;color:#4caf50;font-weight:700;font-variant-numeric:tabular-nums}" +
      "#cs-maint-overlay .cs-note{color:#aab4c3;font-size:13px;margin:6px 0 0}" +
      "</style>" +
      '<div class="cs-card">' +
      '<div class="cs-logo">🛡️ CheatSweep</div>' +
      "<h1>" + esc(t.title) + "</h1>" +
      '<p class="cs-msg">' + esc(msg || t.note) + "</p>" +
      '<p class="cs-eta" id="cs-maint-eta"></p>' +
      '<p class="cs-note">' + esc(t.note) + "</p>" +
      "</div>";
    document.body.appendChild(box);
    var eta = box.querySelector("#cs-maint-eta");
    var tick = function () { eta.textContent = countdown(until, t); };
    tick();
    box._timer = setInterval(tick, 1000);
  }

  function hide() {
    if (!box) return;
    if (box._timer) clearInterval(box._timer);
    box.remove();
    box = null;
  }

  function check() {
    fetch(API, { headers: { Accept: "application/json" }, cache: "no-store" })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (d) {
        if (!d) return;
        if (d.on) show(d.msg, d.until);
        else hide();
      })
      .catch(function () { /* sin red: no molestamos al usuario */ });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", check);
  else check();
  setInterval(check, EVERY);
  document.addEventListener("visibilitychange", function () { if (!document.hidden) check(); });
})();
