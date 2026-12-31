/* ==========================================================================
   The Legend of Zelda Hub — main.js
   Handles mobile sidebar toggle, overlay, and active-link highlighting.
   ========================================================================== */
(function () {
  'use strict';

  document.addEventListener('DOMContentLoaded', function () {
    var toggle = document.querySelector('.menu-toggle');
    var sidebar = document.getElementById('sidebar');
    var overlay = document.getElementById('overlay');
    var links = document.querySelectorAll('.nav-link');

    function openMenu() {
      if (!sidebar) return;
      sidebar.classList.add('open');
      if (overlay) overlay.classList.add('active');
      document.body.style.overflow = 'hidden';
    }

    function closeMenu() {
      if (!sidebar) return;
      sidebar.classList.remove('open');
      if (overlay) overlay.classList.remove('active');
      document.body.style.overflow = '';
    }

    if (toggle && sidebar) {
      toggle.addEventListener('click', function () {
        if (sidebar.classList.contains('open')) {
          closeMenu();
        } else {
          openMenu();
        }
      });
    }

    if (overlay) {
      overlay.addEventListener('click', closeMenu);
    }

    // Close mobile menu when a navigation link is chosen
    links.forEach(function (link) {
      link.addEventListener('click', function () {
        if (window.innerWidth <= 768) {
          closeMenu();
        }
      });
    });

    // Highlight the active sidebar link based on the current page
    var path = window.location.pathname.split('/').pop();
    if (!path || path === '/') path = 'index.html';

    links.forEach(function (link) {
      var href = link.getAttribute('href');
      if (!href) return;
      var target = href.split('/').pop();
      if (target === path) {
        link.classList.add('active');
      }
    });
  });
})();
