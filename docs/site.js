// Copyright (c) 2026 JG Systems Consulting Ltd. See LICENSE.
// SPDX-License-Identifier: MPL-2.0
(function () {
  'use strict';
  var root = document.documentElement;
  root.classList.add('js-reveal');

  // Responsive navigation drawer
  var toggle = document.querySelector('.nav-toggle');
  var panel = document.getElementById('nav-panel');
  if (toggle && panel) {
    var iconOpen = toggle.querySelector('.icon-open');
    var iconClose = toggle.querySelector('.icon-close');
    var header = toggle.closest('header');

    var setDrawerState = function (isOpen) {
      if (isOpen && header) {
        panel.style.top = Math.max(56, Math.round(header.getBoundingClientRect().bottom)) + 'px';
      } else {
        panel.style.top = '';
      }
      toggle.setAttribute('aria-expanded', String(isOpen));
      toggle.setAttribute('aria-label', isOpen ? 'Close menu' : 'Open menu');
      if (iconOpen && iconClose) {
        iconOpen.style.display = isOpen ? 'none' : 'block';
        iconClose.style.display = isOpen ? 'block' : 'none';
      }
    };

    toggle.addEventListener('click', function () {
      var isOpen = panel.classList.toggle('open');
      setDrawerState(isOpen);
    });

    panel.querySelectorAll('a').forEach(function (link) {
      link.addEventListener('click', function () {
        if (panel.classList.contains('open')) {
          panel.classList.remove('open');
          setDrawerState(false);
        }
      });
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && panel.classList.contains('open')) {
        panel.classList.remove('open');
        setDrawerState(false);
        toggle.focus();
      }
    });
  }

  // Scroll reveals
  if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) { return; }
  if (!('IntersectionObserver' in window)) { return; }
  var sections = document.querySelectorAll('main section[id]');
  var pending = [];
  for (var i = 0; i < sections.length; i++) {
    var s = sections[i];
    if (s.getBoundingClientRect().top >= window.innerHeight) {
      s.classList.add('reveal-pending');
      pending.push(s);
    }
  }
  if (!pending.length) { return; }
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (!e.isIntersecting) { return; }
      e.target.classList.remove('reveal-pending');
      e.target.classList.add('revealed');
      io.unobserve(e.target);
    });
  }, { threshold: 0, rootMargin: '0px 0px -10% 0px' });
  pending.forEach(function (s) { io.observe(s); });
})();
