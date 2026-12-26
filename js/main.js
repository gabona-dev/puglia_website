/* Header and mobile menu, on every page. */
(function () {
  'use strict';

  var header = document.querySelector('[data-header]');
  var hero = document.querySelector('[data-hero]');
  if (hero) {
    new IntersectionObserver(function (entries) {
      header.classList.toggle('header--solid', !entries[0].isIntersecting);
    }, { rootMargin: '-72px 0px 0px 0px' }).observe(hero.querySelector('.hero__title'));
  }

  var menu = document.querySelector('[data-menu]');
  document.querySelector('[data-menu-open]').addEventListener('click', function () { menu.showModal(); });
  document.querySelector('[data-menu-close]').addEventListener('click', function () { menu.close(); });
  menu.querySelectorAll('nav a').forEach(function (a) {
    a.addEventListener('click', function () { menu.close(); });
  });
  // Leave the menu if the window grows to a size where the full navigation shows.
  matchMedia('(min-width: 76rem)').addEventListener('change', function (e) { if (e.matches) menu.close(); });

  // Phones: a button to ask for dates, between the cover and the form.
  var bar = document.querySelector('[data-ask-bar]');
  if (bar && hero) {
    var hidden = { cover: true, form: false };
    var show = function () { bar.classList.toggle('is-shown', !hidden.cover && !hidden.form); };
    new IntersectionObserver(function (x) { hidden.cover = x[0].isIntersecting; show(); }).observe(hero);
    new IntersectionObserver(function (x) {
      hidden.form = x[0].isIntersecting || x[0].boundingClientRect.top < 0; show();
    }).observe(document.querySelector('[data-contact]'));
  }

  // Someone arriving from outside in another language gets an offer, never a redirect.
  var offers = {
    en: 'Read this page in English', fr: 'Lire cette page en français',
    de: 'Diese Seite auf Deutsch lesen', it: 'Leggi questa pagina in italiano'
  };
  var own = document.documentElement.lang;
  var wanted = (navigator.languages && navigator.languages[0] || navigator.language || '').slice(0, 2);
  var link = document.querySelector('.menu .langs a[hreflang="' + wanted + '"]');
  if (offers[wanted] && wanted !== own && link && document.referrer.indexOf(location.origin) !== 0) {
    var offer = document.createElement('a');
    offer.className = 'offer';
    offer.href = link.getAttribute('href');
    offer.lang = offer.hreflang = wanted;
    offer.textContent = offers[wanted];
    if (hero) hero.querySelector('.hero__sill').prepend(offer);
    else header.insertAdjacentElement('afterend', offer);
  }
})();
