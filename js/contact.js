/* Enquiry form. It reports success only when the receiving service confirms it. */
(function () {
  'use strict';

  var form = document.querySelector('[data-form]');
  var submit = form.querySelector('[data-submit]');
  var status = form.querySelector('[data-status]');
  var statusTitle = form.querySelector('[data-status-title]');
  var statusText = form.querySelector('[data-status-text]');
  var tools = form.querySelector('[data-status-tools]');
  var copy = form.querySelector('[data-copy]');
  var mailto = form.querySelector('[data-mailto]');
  var stayOnly = form.querySelectorAll('[data-stay-only]');
  var label = submit.textContent;
  var copyLabel = copy.textContent;
  var shown = {};             // which field errors are showing

  var now = new Date();
  var today = [now.getFullYear(), ('0' + (now.getMonth() + 1)).slice(-2), ('0' + now.getDate()).slice(-2)].join('-');

  // In the order in which the fields appear, so that focus goes to the first mistake.
  var rules = {
    arrival: function (v, el) { return el.disabled || !v || v >= today; },
    departure: function (v, el) { return el.disabled || !v || v > (document.getElementById('arrival').value || today); },
    guests: function (v, el) { return el.disabled || el.validity.valid; },
    country: function (v) { return v.trim().length > 1; },
    name: function (v) { return v.trim().length > 1; },
    email: function (v) { return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v.trim()); },
    message: function (v) { return v.trim().length > 1; },
    consent: function (v, el) { return el.checked; }
  };

  function check(id) {
    var el = document.getElementById(id);
    var error = document.getElementById(id + '-error');
    var ok = !!rules[id](el.value, el);
    shown[id] = !ok;
    error.hidden = ok;
    error.textContent = ok ? '' : window.t('error.' + id);
    if (ok) el.removeAttribute('aria-invalid'); else el.setAttribute('aria-invalid', 'true');
    return ok;
  }

  // Correct an error as soon as it is fixed, but never nag before the first attempt.
  Object.keys(rules).forEach(function (id) {
    document.getElementById(id).addEventListener('input', function () { if (shown[id]) check(id); });
  });

  // Dates and guests only matter for a stay.
  function adapt() {
    var stay = document.getElementById('type-stay').checked;
    stayOnly.forEach(function (el) {
      el.hidden = !stay;
      el.querySelector('input').disabled = !stay;
    });
  }
  form.addEventListener('change', adapt);
  document.querySelectorAll('[data-enquiry]').forEach(function (a) {
    a.addEventListener('click', function () {
      document.getElementById('type-' + a.dataset.enquiry).checked = true;
      adapt();
    });
  });

  function asText() {
    var lines = [];
    new FormData(form).forEach(function (value, key) {
      if (value && key !== '_gotcha' && key !== 'privacy_consent') lines.push(key.replace(/_/g, ' ') + ': ' + value);
    });
    return lines.join('\n');
  }

  function report(kind) {
    status.dataset.kind = kind;
    status.hidden = false;
    statusTitle.textContent = window.t('status.' + (kind === 'sent' ? 'sent' : 'failed') + '.title');
    statusText.textContent = window.t('status.' + kind + '.text');
    tools.hidden = kind === 'sent';
    var address = window.SITE.contactEmail;
    mailto.hidden = !address;
    if (address) {
      mailto.href = 'mailto:' + address + '?subject=' + encodeURIComponent('Villa enquiry') + '&body=' + encodeURIComponent(asText());
    }
    status.focus();
  }

  function busy(on) {
    submit.disabled = on;
    submit.textContent = on ? window.t('form.sending') : label;
  }

  form.addEventListener('submit', function (event) {
    event.preventDefault();
    status.hidden = true;

    var failed = Object.keys(rules).filter(function (id) { return !check(id); });
    if (failed.length) { document.getElementById(failed[0]).focus(); return; }
    if (!window.SITE.enquiryEndpoint) return report('off');
    if (form.elements._gotcha.value) return report('failed');   // caught by the spam trap
    if (navigator.onLine === false) return report('offline');

    var data = new FormData(form);
    data.append('language', document.documentElement.lang);
    data.append('_subject', 'Villa enquiry: ' + data.get('enquiry_type'));

    var abort = new AbortController();
    var timer = setTimeout(function () { abort.abort(); }, 20000);
    busy(true);
    fetch(window.SITE.enquiryEndpoint, {
      method: 'POST', body: data, headers: { Accept: 'application/json' }, signal: abort.signal
    }).then(function (response) {
      if (!response.ok) throw new Error('Status ' + response.status);
      form.reset();
      adapt();
      report('sent');
    }).catch(function () {
      report('failed');
    }).finally(function () {
      clearTimeout(timer);
      busy(false);
    });
  });

  copy.addEventListener('click', function () {
    if (!navigator.clipboard) return;
    navigator.clipboard.writeText(asText()).then(function () {
      copy.textContent = window.t('form.copied');
      setTimeout(function () { copy.textContent = copyLabel; }, 2000);
    }, function () { /* the browser refused; the text is still in the form */ });
  });

  document.getElementById('arrival').min = today;
  document.getElementById('arrival').addEventListener('change', function () {
    document.getElementById('departure').min = this.value || today;
  });

  // The page about the sale links here with ?about=purchase.
  if (/[?&]about=purchase\b/.test(location.search)) document.getElementById('type-purchase').checked = true;

  var whatsapp = form.querySelector('[data-whatsapp]');
  if (window.SITE.whatsapp) {
    whatsapp.href = 'https://wa.me/' + window.SITE.whatsapp;
    whatsapp.hidden = false;
  }

  adapt();
})();
