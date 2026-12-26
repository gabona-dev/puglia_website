(function () {
  'use strict';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* Menu */
  var menu = $('[data-menu]');
  $('[data-menu-open]').addEventListener('click', function () { menu.showModal(); });
  $('[data-menu-close]').addEventListener('click', function () { menu.close(); });
  $$('nav a', menu).forEach(function (a) { a.addEventListener('click', function () { menu.close(); }); });
  matchMedia('(min-width: 75rem)').addEventListener('change', function (m) { if (m.matches) menu.close(); });

  var form = $('[data-form]');
  if (!form) return;                       // everything below is for the home page

  /* Header over the cover; phone bar between the cover and the form */
  var bar = $('[data-ask-bar]'), seen = {};
  var watch = new IntersectionObserver(function (entries) {
    entries.forEach(function (x) { seen[x.target.id] = x.isIntersecting; });
    $('[data-header]').classList.toggle('is-solid', !seen.top);
    bar.classList.toggle('is-on', !seen.top && !seen.contact);
  }, { rootMargin: '-80px 0px 0px 0px' });
  watch.observe($('[data-hero]'));
  watch.observe($('[data-contact]'));

  /* Photographs */
  var S = JSON.parse($('#settings').textContent), T = S.text;
  var viewer = $('[data-viewer]'), big = $('img', viewer), at = 0;
  var photos = $$('[data-photo]').map(function (p) { return $('img', p); });
  function show(i) {
    at = (i + photos.length) % photos.length;
    big.src = photos[at].getAttribute('src');
    big.alt = $('p', viewer).textContent = photos[at].alt;
  }
  photos.forEach(function (img, i) {
    var b = document.createElement('button');
    b.type = 'button'; b.className = 'zoom';
    b.setAttribute('aria-label', T.open + ': ' + img.alt);
    b.addEventListener('click', function () { show(i); viewer.showModal(); });
    img.parentNode.appendChild(b);
  });
  $('[data-prev]').addEventListener('click', function () { show(at - 1); });
  $('[data-next]').addEventListener('click', function () { show(at + 1); });
  $('[data-close]').addEventListener('click', function () { viewer.close(); });
  viewer.addEventListener('keydown', function (k) {
    if (k.key === 'ArrowLeft') show(at - 1);
    if (k.key === 'ArrowRight') show(at + 1);
  });
  var x0 = null;
  big.addEventListener('touchstart', function (t) { x0 = t.touches.length === 1 ? t.touches[0].clientX : null; }, { passive: true });
  big.addEventListener('touchend', function (t) {
    if (x0 === null) return;
    var d = t.changedTouches[0].clientX - x0;
    if (Math.abs(d) > 50) show(at + (d < 0 ? 1 : -1));
    x0 = null;
  });

  /* Dates, in the visitor's own time zone */
  function iso(d) { return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }
  function after(day) { var p = day.split('-'); return iso(new Date(+p[0], p[1] - 1, +p[2] + 1)); }
  var today = iso(new Date());
  function pair(a, d) {
    a.min = today;
    function sync() {
      d.min = a.value && a.value >= today ? after(a.value) : after(today);
    }
    a.addEventListener('change', sync); sync();
  }
  var f = form.elements;
  pair(f.arrival, f.departure);
  pair($('#q-arrival'), $('#q-departure'));

  /* Quick form on the cover fills the real one */
  $('[data-quick]').addEventListener('submit', function (s) {
    s.preventDefault();
    $$('[data-copy-to]', this).forEach(function (i) {
      if (!i.value) return;
      f[i.dataset.copyTo].value = i.value;
      f[i.dataset.copyTo].dispatchEvent(new Event('change'));
    });
    $('#contact').scrollIntoView();
    f.name.focus({ preventScroll: true });
  });

  /* Enquiry */
  var submit = $('[data-submit]'), label = submit.textContent, status = $('[data-status]'), about = $('[data-about]');
  function buying() { return !!about && f.about.value === 'purchase'; }
  function adapt() {
    ['arrival', 'departure', 'guests'].forEach(function (n) {
      f[n].closest('.field').hidden = buying();
      f[n].disabled = buying();
    });
  }
  if (about && new URLSearchParams(location.search).get('about') === 'purchase') {
    about.hidden = false;
    f.about.value = 'purchase';
    form.addEventListener('change', adapt);
    adapt();
  }

  var rules = {
    arrival: function (i) { return i.disabled || (!i.validity.badInput && (!i.value || i.value >= today)); },
    departure: function (i) { return i.disabled || (!i.validity.badInput && (!i.value || i.value > (f.arrival.value || today))); },
    guests: function (i) { return i.disabled || i.validity.valid; },
    name: function (i) { return i.value.trim().length > 1; },
    email: function (i) { return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(i.value.trim()); }
  };
  function check(n) {
    var ok = rules[n](f[n]), err = $('#' + n + '-error');
    err.hidden = ok; err.textContent = ok ? '' : T[n];
    if (ok) f[n].removeAttribute('aria-invalid'); else f[n].setAttribute('aria-invalid', 'true');
    return ok;
  }
  Object.keys(rules).forEach(function (n) {
    f[n].addEventListener('input', function () {
      Object.keys(rules).forEach(function (m) { if (f[m].hasAttribute('aria-invalid')) check(m); });
    });
  });
  function valid(names) {
    var bad = names.filter(function (n) { return !check(n); });
    if (bad.length) f[bad[0]].focus();
    return !bad.length;
  }

  function text() {
    var lines = [buying() ? T.hello_buy : T.hello, ''];
    Object.keys(S.labels).forEach(function (n) {
      var i = f[n], v = i.value.trim();
      if (!v || i.disabled) return;
      if (i.type === 'date') { var p = v.split('-'); v = new Date(+p[0], p[1] - 1, +p[2]).toLocaleDateString(document.documentElement.lang, { day: 'numeric', month: 'long', year: 'numeric' }); }
      lines.push(S.labels[n] + ': ' + v);
    });
    return lines.join('\n');
  }
  function report(kind) {
    status.dataset.kind = kind;
    status.hidden = false;
    $('.status__title', status).textContent = T[kind + '_t'];
    $('.status__text', status).textContent = T[kind];
    $('[data-copy]', status).hidden = kind === 'sent';
    status.focus();
  }
  function whatsapp() {
    window.open('https://wa.me/' + S.whatsapp + '?text=' + encodeURIComponent(text()), '_blank', 'noopener');
    report('wa');
  }

  var waButton = $('[data-send-wa]');
  if (waButton) waButton.addEventListener('click', function () { if (valid(['arrival', 'departure', 'guests'])) whatsapp(); });

  form.addEventListener('submit', function (s) {
    s.preventDefault();
    status.hidden = true;
    var all = Object.keys(rules);
    // On WhatsApp the visitor's number is the reply address, so email is not needed.
    if (!S.endpoint && S.whatsapp) all = all.filter(function (n) { return n !== 'email' || f.email.value; });
    if (!valid(all)) return;
    if (!S.endpoint) {
      if (S.whatsapp) return whatsapp();
      if (S.email) {
        location.href = 'mailto:' + S.email + '?subject=' + encodeURIComponent(T.subject) + '&body=' + encodeURIComponent(text());
        return report('mail');
      }
      return report('off');
    }
    var data = new FormData(form);
    data.append('language', document.documentElement.lang);
    data.append('_subject', T.subject + (f.arrival.value && !buying() ? ' ' + f.arrival.value + ' / ' + f.departure.value : ''));
    var abort = new AbortController(), timer = setTimeout(function () { abort.abort(); }, 20000);
    submit.disabled = true; submit.textContent = T.sending;
    fetch(S.endpoint, { method: 'POST', body: data, headers: { Accept: 'application/json' }, signal: abort.signal })
      .then(function (r) { if (!r.ok) throw new Error(r.status); form.reset(); if (about) adapt(); report('sent'); })
      .catch(function () { report('failed'); })
      .finally(function () { clearTimeout(timer); submit.disabled = false; submit.textContent = label; });
  });

  $('[data-copy]').addEventListener('click', function () {
    var b = this;
    if (navigator.clipboard) navigator.clipboard.writeText(text()).then(function () {
      b.textContent = T.copied;
      setTimeout(function () { b.textContent = T.copy; }, 2000);
    }, function () {});
  });
})();
