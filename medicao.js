// Medição dos anúncios (Google Ads, tag GTM-NSZJJW97), 07/12/2026.
// - Só ativa cookies de anúncio/estatística depois que o visitante aceita (LGPD; Consent Mode v2).
// - Registra o clique nos botões das lojas (Amazon, UICLAP) como evento "clique_loja".
(function () {
  var CHAVE = 'consentimento-medicao';
  var lang = (document.documentElement.lang || 'pt').slice(0, 2);
  var TXT = {
    pt: { msg: 'Usamos cookies para saber se nossos anúncios funcionam. Você aceita?', sim: 'Aceitar', nao: 'Recusar' },
    en: { msg: 'We use cookies to see whether our ads work. Do you accept?', sim: 'Accept', nao: 'Decline' },
    es: { msg: 'Usamos cookies para saber si nuestros anuncios funcionan. ¿Acepta?', sim: 'Aceptar', nao: 'Rechazar' },
  }[lang] || null;

  function ler() { try { return localStorage.getItem(CHAVE); } catch (e) { return null; } }
  function gravar(v) { try { localStorage.setItem(CHAVE, v); } catch (e) {} }
  function aplicar(v) {
    if (typeof gtag !== 'function') return;
    var g = v === 'sim' ? 'granted' : 'denied';
    gtag('consent', 'update', { ad_storage: g, ad_user_data: g, ad_personalization: g, analytics_storage: g });
  }

  function aviso() {
    if (!TXT || ler()) return;
    var c = document.createElement('div');
    c.className = 'aviso-cookies';
    c.setAttribute('role', 'region');
    c.setAttribute('aria-label', 'Cookies');
    var p = document.createElement('p');
    p.textContent = TXT.msg;
    var b1 = document.createElement('button');
    b1.type = 'button'; b1.className = 'botao peq cheio'; b1.textContent = TXT.sim;
    var b2 = document.createElement('button');
    b2.type = 'button'; b2.className = 'botao peq'; b2.textContent = TXT.nao;
    function fim(v) { gravar(v); aplicar(v); c.remove(); }
    b1.addEventListener('click', function () { fim('sim'); });
    b2.addEventListener('click', function () { fim('nao'); });
    var d = document.createElement('div');
    d.className = 'aviso-botoes';
    d.append(b1, b2);
    c.append(p, d);
    document.body.appendChild(c);
  }

  var salvo = ler();
  if (salvo) aplicar(salvo);

  document.addEventListener('click', function (ev) {
    var a = ev.target.closest && ev.target.closest('a[href]');
    if (!a) return;
    var h = a.href || '';
    var loja = /amazon\./i.test(h) ? 'amazon' : /uiclap\./i.test(h) ? 'uiclap' : null;
    if (!loja) return;
    window.dataLayer = window.dataLayer || [];
    window.dataLayer.push({ event: 'clique_loja', loja: loja, destino: h, pagina: location.pathname });
    if (typeof gtag === 'function') gtag('event', 'conversion', { send_to: 'AW-18619296612/VFphCP_Y7cYdEOTWr65F', transport_type: 'beacon' });
  }, true);

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', aviso);
  else aviso();
})();
