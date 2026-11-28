(function () {
  var toggle = document.getElementById('sidebarToggle');
  var drawer = document.getElementById('sideDrawer');
  var overlay = document.getElementById('sideOverlay');
  var closeBtn = document.getElementById('sideClose');
  if (!toggle || !drawer || !overlay || !closeBtn) { return; }

  function openDrawer() {
    drawer.classList.add('is-open');
    overlay.classList.add('is-open');
    drawer.setAttribute('aria-hidden', 'false');
    toggle.setAttribute('aria-expanded', 'true');
    document.body.classList.add('side-open');
    closeBtn.focus();
  }

  function closeDrawer() {
    drawer.classList.remove('is-open');
    overlay.classList.remove('is-open');
    drawer.setAttribute('aria-hidden', 'true');
    toggle.setAttribute('aria-expanded', 'false');
    document.body.classList.remove('side-open');
    toggle.focus();
  }

  toggle.addEventListener('click', function () {
    if (drawer.classList.contains('is-open')) { closeDrawer(); } else { openDrawer(); }
  });
  closeBtn.addEventListener('click', closeDrawer);
  overlay.addEventListener('click', closeDrawer);
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && drawer.classList.contains('is-open')) { closeDrawer(); }
  });
})();
