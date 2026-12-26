/* The day: keeps the four words in step with the scene on screen.
   The scenes slide over each other with CSS alone; without this script
   the section still reads correctly from top to bottom. */
(function () {
  'use strict';

  var tabs = Array.prototype.slice.call(document.querySelectorAll('[data-tabs] a'));
  var bar = document.querySelector('[data-tabs]');
  var chapters = Array.prototype.slice.call(document.querySelectorAll('[data-chapter]'));
  var stage = document.querySelector('[data-stage]');
  var waiting = false;

  // Where each scene starts, whether or not it is currently pinned.
  function starts() {
    var y = stage.getBoundingClientRect().top + scrollY - parseFloat(getComputedStyle(bar).top);
    return chapters.map(function (c) {
      var start = y;
      y += c.offsetHeight;
      return start;
    });
  }

  function update() {
    waiting = false;
    var now = 0;
    starts().forEach(function (y, i) { if (scrollY >= y - innerHeight * 0.4) now = i; });
    tabs.forEach(function (tab, i) {
      if (i === now) tab.setAttribute('aria-current', 'true'); else tab.removeAttribute('aria-current');
    });
  }

  tabs.forEach(function (tab, i) {
    tab.addEventListener('click', function (event) {
      event.preventDefault();
      scrollTo({ top: Math.ceil(starts()[i]) });
    });
  });
  addEventListener('scroll', function () {
    if (!waiting) { waiting = true; requestAnimationFrame(update); }
  }, { passive: true });
  addEventListener('resize', update);
  update();
})();
